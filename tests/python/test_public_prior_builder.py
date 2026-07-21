import importlib.util
import json
import sqlite3
import stat
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).parents[2]
BUILDER = ROOT / "tools/build_public_prior.py"
FIXTURE_MODULE = ROOT / "tests/fixtures/private/create_synthetic_db.py"
FIXTURE_SPEC = importlib.util.spec_from_file_location("synthetic_db", FIXTURE_MODULE)
assert FIXTURE_SPEC is not None and FIXTURE_SPEC.loader is not None
synthetic_db = importlib.util.module_from_spec(FIXTURE_SPEC)
FIXTURE_SPEC.loader.exec_module(synthetic_db)

BUILDER_SPEC = importlib.util.spec_from_file_location("public_prior_builder", BUILDER)
assert BUILDER_SPEC is not None and BUILDER_SPEC.loader is not None
public_prior_builder = importlib.util.module_from_spec(BUILDER_SPEC)
BUILDER_SPEC.loader.exec_module(public_prior_builder)


@pytest.fixture
def builder_output(tmp_path):
    database = tmp_path / "synthetic.sqlite"
    output = tmp_path / "public-prior.json"
    synthetic_db.create_synthetic_db(database)
    result = subprocess.run(
        [sys.executable, str(BUILDER), "--db", str(database), "--output", str(output)],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(output.read_text(encoding="utf-8"))


def test_builder_excludes_cells_below_twenty(builder_output):
    exported_keys = {
        (cell["current_state"], cell["previous_persona"], cell["candidate_persona"])
        for cell in builder_output["cells"]
    }
    assert ("pressure", "理想女儿", "心理师") not in exported_keys


def test_builder_never_exports_private_counts(builder_output):
    serialized = json.dumps(builder_output)
    assert "n_samples" not in serialized
    assert "private_count" not in serialized
    assert "effective_sample_size" not in serialized


def test_probabilities_are_rounded_to_five_percent(builder_output):
    for cell in builder_output["cells"]:
        for group in ("next_state_probabilities", "outcome_probabilities"):
            assert all(round(value * 20) == value * 20 for value in cell[group].values())


def test_builder_writes_required_fixed_metadata(builder_output):
    assert builder_output["model_version"] == "public-prior-v1"
    assert builder_output["provenance"] == [
        "creator-derived",
        "privacy-coarsened",
        "not population-calibrated",
    ]
    assert builder_output["minimum_private_support"] == 20
    assert builder_output["probability_increment"] == 0.05
    assert builder_output["prior_strength"] == 8
    assert builder_output["half_life_days"] == 7


def test_builder_rejects_output_path_resolving_to_private_database(tmp_path):
    database = tmp_path / "synthetic.sqlite"
    synthetic_db.create_synthetic_db(database)
    original_bytes = database.read_bytes()

    result = subprocess.run(
        [sys.executable, str(BUILDER), "--db", str(database), "--output", str(tmp_path / "." / database.name)],
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 1
    assert "must not resolve to the private database" in result.stderr
    assert database.read_bytes() == original_bytes


def test_builder_reads_a_read_only_database_without_modifying_it(tmp_path):
    database = tmp_path / "synthetic.sqlite"
    output = tmp_path / "public-prior.json"
    synthetic_db.create_synthetic_db(database)
    original_bytes = database.read_bytes()
    database.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    try:
        result = subprocess.run(
            [sys.executable, str(BUILDER), "--db", str(database), "--output", str(output)],
            text=True,
            capture_output=True,
            check=False,
        )
    finally:
        database.chmod(stat.S_IRUSR | stat.S_IWUSR)

    assert result.returncode == 0, result.stderr
    assert database.read_bytes() == original_bytes


def test_read_observations_treats_exactly_forty_eight_hours_as_consecutive(tmp_path):
    database = tmp_path / "boundary.sqlite"
    _create_boundary_database(database)

    observations = public_prior_builder.read_observations(database)

    assert observations[1]["previous_persona"] == "理想女儿"


def test_read_observations_resets_previous_persona_past_forty_eight_hours(tmp_path):
    database = tmp_path / "boundary.sqlite"
    _create_boundary_database(database, extra_seconds=1)

    observations = public_prior_builder.read_observations(database)

    assert observations[1]["previous_persona"] is None


def test_outcome_mapping_applies_escalation_priority_over_other_signals():
    row = {
        "immediate_outcome": "deescalated",
        "forty_eight_h_behavior": "new_offensive",
    }

    assert public_prior_builder.outcome_for(row) == "escalated"


def test_largest_remainder_rounding_preserves_distribution_total():
    distribution = public_prior_builder.round_distribution(
        ("cooled", "held", "continued", "escalated"),
        public_prior_builder.Counter({"cooled": 5, "held": 4, "continued": 3}),
    )

    assert sum(distribution.values()) == 1.0
    assert all(abs(value * 20 - round(value * 20)) < 1e-9 for value in distribution.values())
    assert distribution == {"cooled": 0.4, "held": 0.3, "continued": 0.25, "escalated": 0.05}


def _create_boundary_database(path: Path, extra_seconds: int = 0) -> None:
    connection = sqlite3.connect(path)
    try:
        connection.executescript(synthetic_db.SCHEMA)
        connection.executemany(
            "INSERT INTO exchanges (id, her_timestamp) VALUES (?, ?)",
            [
                (1, "2030-01-01T00:00:00+00:00"),
                (2, f"2030-01-03T00:00:{extra_seconds:02d}+00:00"),
            ],
        )
        connection.executemany(
            """INSERT INTO annotations
            (exchange_id, trigger_type, persona_used, immediate_outcome, forty_eight_h_behavior)
            VALUES (?, ?, ?, ?, ?)""",
            [
                (1, "非情绪性日常", "理想女儿", "topic_closed", "silence"),
                (2, "控制攻势", "工作牛马", "deescalated", "warm_shift"),
            ],
        )
        connection.commit()
    finally:
        connection.close()
