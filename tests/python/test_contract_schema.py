import json
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).parents[2]


def test_basic_transition_fixture_matches_schema():
    schema = json.loads((ROOT / "shared/model-schema.json").read_text())
    fixture = json.loads((ROOT / "tests/fixtures/contracts/basic-transition.json").read_text())
    Draft202012Validator(schema).validate(fixture)
