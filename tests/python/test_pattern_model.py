from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).parents[2]
MODULE_PATH = ROOT / "skills/anti-npd-agent/scripts/pattern_model.py"
SPEC = importlib.util.spec_from_file_location("pattern_model", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
pattern_model = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pattern_model)

compute_model = pattern_model.compute_model
evidence_level = pattern_model.evidence_level
marginal_interval = pattern_model.marginal_interval
recency_weight = pattern_model.recency_weight


@pytest.fixture
def engine():
    return compute_model


@pytest.fixture
def prior():
    states = [
        "ordinary_contact",
        "soft_probe",
        "anxiety",
        "scrutiny",
        "pressure",
        "boundary",
        "cooling",
        "continued_pressure",
        "reopening",
    ]
    return {
        "model_version": "public-prior-v1",
        "provenance": [
            "creator-derived",
            "privacy-coarsened",
            "not population-calibrated",
        ],
        "minimum_private_support": 20,
        "prior_strength": 8,
        "half_life_days": 7,
        "cells": [
            {
                "current_state": "pressure",
                "previous_persona": "理想女儿",
                "candidate_persona": "工作牛马",
                "next_state_probabilities": {
                    state: 1.0 if state == "cooling" else 0.0 for state in states
                },
                "outcome_probabilities": {
                    "cooled": 1.0,
                    "held": 0.0,
                    "continued": 0.0,
                    "escalated": 0.0,
                },
            },
            {
                "current_state": "pressure",
                "previous_persona": "理想女儿",
                "candidate_persona": "心理师",
                "next_state_probabilities": {
                    state: 1.0 if state == "continued_pressure" else 0.0
                    for state in states
                },
                "outcome_probabilities": {
                    "cooled": 0.0,
                    "held": 0.0,
                    "continued": 1.0,
                    "escalated": 0.0,
                },
            },
        ],
    }


@pytest.fixture
def exact_payload():
    return json.loads((ROOT / "tests/fixtures/contracts/basic-transition.json").read_text())


@pytest.fixture
def sparse_payload():
    return json.loads((ROOT / "tests/fixtures/contracts/sparse-transition.json").read_text())


def test_recency_weight_uses_seven_day_half_life():
    as_of = datetime(2026, 7, 20, tzinfo=timezone.utc)
    occurred = datetime(2026, 7, 13, tzinfo=timezone.utc)
    assert recency_weight(occurred, as_of, half_life_days=7) == 0.5


def test_evidence_levels_use_effective_sample_size():
    assert evidence_level(2.99) == "very_limited"
    assert evidence_level(3.0) == "emerging"
    assert evidence_level(7.99) == "emerging"
    assert evidence_level(8.0) == "established"


def test_marginal_interval_bounds_the_dirichlet_mean():
    lower, upper = marginal_interval(4.0, 8.0)
    assert lower < 0.5 < upper
    assert 0.0 <= lower <= upper <= 1.0


def test_exact_transition_outranks_global_fallback(engine, prior, exact_payload):
    result = engine(prior, exact_payload)
    assert result["candidates"][0]["persona"] == "工作牛马"
    assert result["candidates"][0]["evidence_source"] == "state_previous_candidate"


def test_sparse_payload_uses_public_prior(engine, prior, sparse_payload):
    result = engine(prior, sparse_payload)
    assert result["candidates"][0]["evidence_source"] in {
        "state_candidate",
        "candidate",
        "global_prior",
    }
    assert sum(result["candidates"][0]["outcome_probabilities"].values()) == 1.0


def test_candidates_use_deterministic_tie_breaking(engine, prior, sparse_payload):
    result = engine(prior, sparse_payload)
    personas = [candidate["persona"] for candidate in result["candidates"]]
    assert personas == sorted(personas)


def test_rejects_conflicting_public_prior_strength(engine, prior, sparse_payload):
    prior["prior_strength"] = 7

    with pytest.raises(ValueError, match="prior_strength must be 8"):
        engine(prior, sparse_payload)


def test_accepts_audited_public_prior_without_per_cell_support(engine, sparse_payload):
    prior = json.loads((ROOT / "models/public-prior-v1.json").read_text())

    result = engine(prior, sparse_payload)

    assert result["candidates"]


def test_rejects_public_prior_metadata_below_minimum_private_support(
    engine, prior, sparse_payload
):
    prior["minimum_private_support"] = 19

    with pytest.raises(ValueError, match="minimum_private_support must be at least 20"):
        engine(prior, sparse_payload)


def test_cli_writes_valid_json_to_stdout(tmp_path, prior, sparse_payload):
    prior_path = tmp_path / "public-prior.json"
    prior_path.write_text(json.dumps(prior), encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(MODULE_PATH), "--prior", str(prior_path)],
        input=json.dumps(sparse_payload),
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stderr == ""
    assert json.loads(result.stdout)["candidates"]


def test_cli_reports_malformed_json_to_stderr_and_fails(tmp_path, prior):
    prior_path = tmp_path / "public-prior.json"
    prior_path.write_text(json.dumps(prior), encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(MODULE_PATH), "--prior", str(prior_path)],
        input="{not valid json",
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode != 0
    assert result.stdout == ""
    assert result.stderr.startswith("pattern_model: ")
