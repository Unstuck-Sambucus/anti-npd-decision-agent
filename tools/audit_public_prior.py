"""Validate that a public prior contains only coarsened, contract-safe data."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


STATES = {"ordinary_contact", "soft_probe", "anxiety", "scrutiny", "pressure", "boundary", "cooling", "continued_pressure", "reopening"}
PERSONAS = {"心理师", "破碎者", "以毒攻毒", "工作牛马", "暴怒者", "理想女儿", "非情绪性日常"}
RANKABLE_PERSONAS = PERSONAS - {"非情绪性日常"}
OUTCOMES = {"cooled", "held", "continued", "escalated"}
PROVENANCE = ["creator-derived", "privacy-coarsened", "not population-calibrated"]
COUNT_KEY = re.compile(r"count|samples|private_n|source_n", re.IGNORECASE)
TEXT_KEY = re.compile(r"message|topic|note|name|timestamp|life_phase", re.IGNORECASE)


def audit_keys(value: object) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if COUNT_KEY.search(key):
                raise ValueError(f"count-like key is forbidden: {key}")
            if TEXT_KEY.search(key):
                raise ValueError(f"free-text key is forbidden: {key}")
            audit_keys(child)
    elif isinstance(value, list):
        for child in value:
            audit_keys(child)


def audit_distribution(name: str, distribution: object, expected_keys: set[str]) -> None:
    if not isinstance(distribution, dict) or set(distribution) != expected_keys:
        raise ValueError(f"{name} must contain exactly the canonical keys")
    if not all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in distribution.values()):
        raise ValueError(f"{name} probabilities must be numeric")
    if not all(abs(value * 20 - round(value * 20)) < 1e-9 for value in distribution.values()):
        raise ValueError(f"{name} probabilities must be multiples of 0.05")
    if abs(sum(distribution.values()) - 1.0) > 1e-9:
        raise ValueError(f"{name} probabilities must sum to 1.0")


def audit_prior(prior: object) -> None:
    if not isinstance(prior, dict):
        raise ValueError("public prior must be a JSON object")
    audit_keys(prior)
    if prior.get("model_version") != "public-prior-v1":
        raise ValueError("model_version must be public-prior-v1")
    if prior.get("provenance") != PROVENANCE:
        raise ValueError("required provenance labels are missing")
    if prior.get("minimum_private_support") != 20:
        raise ValueError("minimum_private_support must be 20")
    if prior.get("probability_increment") != 0.05:
        raise ValueError("probability_increment must be 0.05")
    if prior.get("prior_strength") != 8:
        raise ValueError("prior_strength must be 8")
    if prior.get("half_life_days") != 7:
        raise ValueError("half_life_days must be 7")
    cells = prior.get("cells")
    if not isinstance(cells, list):
        raise ValueError("cells must be a list")
    for cell in cells:
        if not isinstance(cell, dict):
            raise ValueError("cells must contain objects")
        if cell.get("current_state") not in STATES:
            raise ValueError("unknown state")
        if cell.get("previous_persona") is not None and cell.get("previous_persona") not in PERSONAS:
            raise ValueError("unknown persona")
        if cell.get("candidate_persona") not in RANKABLE_PERSONAS:
            raise ValueError("unknown persona")
        audit_distribution("next_state_probabilities", cell.get("next_state_probabilities"), STATES)
        audit_distribution("outcome_probabilities", cell.get("outcome_probabilities"), OUTCOMES)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        audit_prior(json.loads(args.path.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as error:
        print(f"audit_public_prior: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
