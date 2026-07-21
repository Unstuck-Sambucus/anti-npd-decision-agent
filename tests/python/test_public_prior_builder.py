import importlib.util
import json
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
