import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).parents[2]
BUILDER = ROOT / "tools/build_public_prior.py"
AUDIT = ROOT / "tools/audit_public_prior.py"
FIXTURE_MODULE = ROOT / "tests/fixtures/private/create_synthetic_db.py"
FIXTURE_SPEC = importlib.util.spec_from_file_location("synthetic_db_audit", FIXTURE_MODULE)
assert FIXTURE_SPEC is not None and FIXTURE_SPEC.loader is not None
synthetic_db = importlib.util.module_from_spec(FIXTURE_SPEC)
FIXTURE_SPEC.loader.exec_module(synthetic_db)


@pytest.fixture
def public_prior_path(tmp_path):
    database = tmp_path / "synthetic.sqlite"
    output = tmp_path / "public-prior.json"
    synthetic_db.create_synthetic_db(database)
    build = subprocess.run(
        [sys.executable, str(BUILDER), "--db", str(database), "--output", str(output)],
        text=True,
        capture_output=True,
        check=False,
    )
    assert build.returncode == 0, build.stderr
    return output


def run_audit(path: Path):
    return subprocess.run(
        [sys.executable, str(AUDIT), str(path)],
        text=True,
        capture_output=True,
        check=False,
    )


def test_audit_accepts_builder_output(public_prior_path):
    result = run_audit(public_prior_path)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    ("mutation", "expected_message"),
    [
        (lambda prior: prior.__setitem__("provenance", ["creator-derived"]), "provenance"),
        (lambda prior: prior["cells"][0].__setitem__("current_state", "unknown"), "unknown state"),
        (lambda prior: prior["cells"][0]["outcome_probabilities"].__setitem__("held", 0.03), "0.05"),
        (lambda prior: prior["cells"][0].__setitem__("private_count", 25), "count-like"),
        (lambda prior: prior["cells"][0].__setitem__("message", "synthetic text"), "free-text"),
        (lambda prior: prior.__setitem__("prior_strength", 7), "prior_strength"),
    ],
)
def test_audit_rejects_privacy_or_contract_violations(public_prior_path, mutation, expected_message):
    prior = json.loads(public_prior_path.read_text(encoding="utf-8"))
    mutation(prior)
    public_prior_path.write_text(json.dumps(prior), encoding="utf-8")

    result = run_audit(public_prior_path)

    assert result.returncode != 0
    assert expected_message in result.stderr
