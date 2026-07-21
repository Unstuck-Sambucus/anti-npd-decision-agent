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


def test_invalid_probability_map_key_is_rejected(schema):
    prior_cell = {
        "current_state": "pressure",
        "previous_persona": None,
        "candidate_persona": "工作牛马",
        "next_state_probabilities": {"cooling": 0.5, "unknown_state": 0.5},
        "outcome_probabilities": {"cooled": 0.25, "held": 0.25, "continued": 0.25, "escalated": 0.25},
        "effective_sample_size": 20
    }
    with pytest.raises(ValidationError):
        Draft202012Validator(schema).validate(prior_cell)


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
