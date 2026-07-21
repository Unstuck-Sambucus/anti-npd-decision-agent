import json
from copy import deepcopy
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).parents[2]


@pytest.fixture
def contract():
    return json.loads((ROOT / "tests/fixtures/contracts/basic-transition.json").read_text())


@pytest.fixture
def schema():
    return json.loads((ROOT / "shared/model-schema.json").read_text())


def assert_invalid(schema, contract):
    with pytest.raises(ValidationError):
        Draft202012Validator(schema).validate(contract)


def assert_invalid_prior_cell(schema, prior_cell):
    prior_cell_schema = deepcopy(schema["$defs"]["PriorCell"])
    prior_cell_schema["$defs"] = schema["$defs"]
    with pytest.raises(ValidationError):
        Draft202012Validator(prior_cell_schema).validate(prior_cell)


def assert_valid_candidate_result(schema, candidate_result):
    candidate_result_schema = deepcopy(schema["$defs"]["CandidateResult"])
    candidate_result_schema["$defs"] = schema["$defs"]
    Draft202012Validator(candidate_result_schema).validate(candidate_result)


def test_basic_transition_fixture_matches_schema(schema, contract):
    Draft202012Validator(schema).validate(contract)


def test_unknown_public_prior_property_is_rejected(schema, contract):
    contract["public_prior"]["source"] = "private corpus"
    assert_invalid(schema, contract)


def test_nullable_fields_reject_null_for_non_nullable_values(schema, contract):
    contract["current_state"] = None
    assert_invalid(schema, contract)


def test_non_rankable_candidate_persona_is_rejected(schema, contract):
    contract["candidate_personas"] = ["非情绪性日常"]
    assert_invalid(schema, contract)


def test_invalid_probability_map_key_is_rejected_by_prior_cell_definition(schema):
    prior_cell = {
        "current_state": "pressure",
        "previous_persona": None,
        "candidate_persona": "工作牛马",
        "next_state_probabilities": {"cooling": 0.5, "unknown_state": 0.5},
        "outcome_probabilities": {"cooled": 0.25, "held": 0.25, "continued": 0.25, "escalated": 0.25},
    }
    assert_invalid_prior_cell(schema, prior_cell)


def test_public_prior_cell_does_not_require_effective_sample_size(schema):
    prior_cell = {
        "current_state": "pressure",
        "previous_persona": None,
        "candidate_persona": "工作牛马",
        "next_state_probabilities": {
            "ordinary_contact": 0.0,
            "soft_probe": 0.0,
            "anxiety": 0.0,
            "scrutiny": 0.0,
            "pressure": 0.0,
            "boundary": 0.0,
            "cooling": 0.0,
            "continued_pressure": 0.0,
            "reopening": 0.0,
        },
        "outcome_probabilities": {
            "cooled": 0.0,
            "held": 0.0,
            "continued": 0.0,
            "escalated": 0.0,
        },
    }
    prior_cell_schema = deepcopy(schema["$defs"]["PriorCell"])
    prior_cell_schema["$defs"] = schema["$defs"]
    Draft202012Validator(prior_cell_schema).validate(prior_cell)


def test_public_prior_cell_rejects_effective_sample_size(schema):
    prior_cell = {
        "current_state": "pressure",
        "previous_persona": None,
        "candidate_persona": "工作牛马",
        "next_state_probabilities": {
            "ordinary_contact": 0.05,
            "soft_probe": 0.05,
            "anxiety": 0.1,
            "scrutiny": 0.1,
            "pressure": 0.2,
            "boundary": 0.1,
            "cooling": 0.15,
            "continued_pressure": 0.15,
            "reopening": 0.1,
        },
        "outcome_probabilities": {
            "cooled": 0.25,
            "held": 0.25,
            "continued": 0.25,
            "escalated": 0.25,
        },
        "effective_sample_size": 20,
    }
    assert_invalid_prior_cell(schema, prior_cell)


@pytest.mark.parametrize("map_name", ["next_state_probabilities", "outcome_probabilities"])
def test_probability_maps_require_every_canonical_key(schema, map_name):
    prior_cell = {
        "current_state": "pressure",
        "previous_persona": None,
        "candidate_persona": "工作牛马",
        "next_state_probabilities": {
            "ordinary_contact": 0.05,
            "soft_probe": 0.05,
            "anxiety": 0.1,
            "scrutiny": 0.1,
            "pressure": 0.2,
            "boundary": 0.1,
            "cooling": 0.15,
            "continued_pressure": 0.15,
            "reopening": 0.1,
        },
        "outcome_probabilities": {
            "cooled": 0.25,
            "held": 0.25,
            "continued": 0.25,
            "escalated": 0.25,
        },
    }
    del prior_cell[map_name][next(iter(prior_cell[map_name]))]
    assert_invalid_prior_cell(schema, prior_cell)


@pytest.mark.parametrize("map_name", ["next_state_probabilities", "outcome_probabilities"])
def test_probability_maps_require_five_percentage_point_increments(schema, map_name):
    prior_cell = {
        "current_state": "pressure",
        "previous_persona": None,
        "candidate_persona": "工作牛马",
        "next_state_probabilities": {
            "ordinary_contact": 0.05,
            "soft_probe": 0.05,
            "anxiety": 0.1,
            "scrutiny": 0.1,
            "pressure": 0.2,
            "boundary": 0.1,
            "cooling": 0.15,
            "continued_pressure": 0.15,
            "reopening": 0.1,
        },
        "outcome_probabilities": {
            "cooled": 0.25,
            "held": 0.25,
            "continued": 0.25,
            "escalated": 0.25,
        },
    }
    prior_cell[map_name][next(iter(prior_cell[map_name]))] = 0.01
    assert_invalid_prior_cell(schema, prior_cell)


def test_candidate_result_allows_precise_engine_posterior_probabilities(schema):
    candidate_result = {
        "persona": "工作牛马",
        "next_state_probabilities": {
            "ordinary_contact": 0.03,
            "soft_probe": 0.07,
            "anxiety": 0.11,
            "scrutiny": 0.13,
            "pressure": 0.19,
            "boundary": 0.09,
            "cooling": 0.17,
            "continued_pressure": 0.12,
            "reopening": 0.09,
        },
        "outcome_probabilities": {
            "cooled": 0.23,
            "held": 0.27,
            "continued": 0.31,
            "escalated": 0.19,
        },
        "expected_utility": 0.42,
        "evidence_source": "candidate",
        "effective_sample_size": 3.5,
    }
    assert_valid_candidate_result(schema, candidate_result)


def test_model_result_allows_precise_engine_posterior_probabilities(schema):
    model_result = {
        "schema_version": 1,
        "model_version": "public-prior-v1",
        "as_of": "2026-07-20T12:00:00+00:00",
        "current_state": "pressure",
        "candidates": [{
            "persona": "工作牛马",
            "next_state_probabilities": {
                "ordinary_contact": 0.03,
                "soft_probe": 0.07,
                "anxiety": 0.11,
                "scrutiny": 0.13,
                "pressure": 0.19,
                "boundary": 0.09,
                "cooling": 0.17,
                "continued_pressure": 0.12,
                "reopening": 0.09,
            },
            "outcome_probabilities": {
                "cooled": 0.23,
                "held": 0.27,
                "continued": 0.31,
                "escalated": 0.19,
            },
            "expected_utility": 0.42,
            "evidence_source": "candidate",
            "effective_sample_size": 3.5,
        }],
    }
    model_result_schema = deepcopy(schema["$defs"]["ModelResult"])
    model_result_schema["$defs"] = schema["$defs"]
    Draft202012Validator(model_result_schema).validate(model_result)


@pytest.mark.parametrize(
    "field",
    ["provenance", "minimum_private_support", "probability_increment", "prior_strength", "half_life_days"],
)
def test_public_prior_metadata_fields_are_required(schema, contract, field):
    invalid_contract = deepcopy(contract)
    del invalid_contract["public_prior"][field]
    assert_invalid(schema, invalid_contract)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("provenance", ["creator-derived", "privacy-coarsened"]),
        ("minimum_private_support", 19),
        ("probability_increment", 0.1),
        ("prior_strength", 7),
        ("half_life_days", 14),
    ],
)
def test_public_prior_metadata_invariants_are_required(schema, contract, field, value):
    invalid_contract = deepcopy(contract)
    invalid_contract["public_prior"][field] = value
    assert_invalid(schema, invalid_contract)
