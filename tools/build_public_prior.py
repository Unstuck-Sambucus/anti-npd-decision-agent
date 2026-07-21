"""Build a privacy-coarsened public prior from a read-only SQLite database."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import quote


TRIGGER_TO_STATE = {
    "缓和试探": "soft_probe",
    "焦虑爆发": "anxiety",
    "审视质问": "scrutiny",
    "控制攻势": "pressure",
    "情感勒索": "pressure",
    "健康恐吓": "pressure",
    "非情绪性日常": "ordinary_contact",
}

STATES = (
    "ordinary_contact",
    "soft_probe",
    "anxiety",
    "scrutiny",
    "pressure",
    "boundary",
    "cooling",
    "continued_pressure",
    "reopening",
)
PERSONAS = ("心理师", "破碎者", "以毒攻毒", "工作牛马", "暴怒者", "理想女儿", "非情绪性日常")
RANKABLE_PERSONAS = PERSONAS[:-1]
OUTCOMES = ("cooled", "held", "continued", "escalated")
MINIMUM_PRIVATE_SUPPORT = 20
PRIOR_STRENGTH = 8
PROBABILITY_INCREMENT = 0.05
HALF_LIFE_DAYS = 7
PROVENANCE = ["creator-derived", "privacy-coarsened", "not population-calibrated"]


def parse_timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def outcome_for(row: sqlite3.Row) -> str:
    if row["immediate_outcome"] == "escalated" or row["forty_eight_h_behavior"] == "new_offensive":
        return "escalated"
    if row["forty_eight_h_behavior"] == "continued_pressure":
        return "continued"
    if row["immediate_outcome"] in {"deescalated", "topic_closed"} or row["forty_eight_h_behavior"] in {"warm_shift", "silence"}:
        return "cooled"
    return "held"


def next_state_for(outcome: str) -> str:
    return {
        "cooled": "cooling",
        "continued": "continued_pressure",
        "escalated": "reopening",
        "held": "boundary",
    }[outcome]


def shrink(probability: float, categories: int) -> float:
    return 0.8 * probability + 0.2 * (1 / categories)


def round_distribution(keys: tuple[str, ...], counts: Counter[str]) -> dict[str, float]:
    total = sum(counts.values())
    if total <= 0:
        raise ValueError("distribution has no supporting observations")
    scaled = {
        key: shrink(counts[key] / total, len(keys)) / PROBABILITY_INCREMENT
        for key in keys
    }
    buckets = {key: int(scaled[key]) for key in keys}
    remaining = int(round(1 / PROBABILITY_INCREMENT)) - sum(buckets.values())
    for key in sorted(keys, key=lambda item: (-(scaled[item] - buckets[item]), item))[:remaining]:
        buckets[key] += 1
    increments = int(round(1 / PROBABILITY_INCREMENT))
    return {key: buckets[key] / increments for key in keys}


def read_observations(db_path: Path) -> list[dict[str, object]]:
    uri = f"file:{quote(str(db_path.resolve()))}?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute(
            """SELECT exchanges.her_timestamp, annotations.trigger_type, annotations.persona_used,
                      annotations.immediate_outcome, annotations.forty_eight_h_behavior
               FROM exchanges JOIN annotations ON annotations.exchange_id = exchanges.id
               ORDER BY exchanges.her_timestamp, exchanges.id"""
        ).fetchall()
    finally:
        connection.close()

    observations = []
    previous_row = None
    for row in rows:
        state = TRIGGER_TO_STATE.get(row["trigger_type"])
        persona = row["persona_used"]
        if state is None or persona not in RANKABLE_PERSONAS:
            previous_row = row
            continue
        previous_persona = None
        if previous_row is not None:
            elapsed_hours = (parse_timestamp(row["her_timestamp"]) - parse_timestamp(previous_row["her_timestamp"])).total_seconds() / 3600
            if elapsed_hours <= 48:
                previous_persona = previous_row["persona_used"]
        outcome = outcome_for(row)
        observations.append(
            {
                "current_state": state,
                "previous_persona": previous_persona,
                "candidate_persona": persona,
                "next_state": next_state_for(outcome),
                "outcome": outcome,
            }
        )
        previous_row = row
    return observations


def build_public_prior(db_path: Path) -> dict[str, object]:
    grouped: dict[tuple[str, str | None, str], list[dict[str, object]]] = defaultdict(list)
    for observation in read_observations(db_path):
        key = (
            observation["current_state"],
            observation["previous_persona"],
            observation["candidate_persona"],
        )
        grouped[key].append(observation)

    cells = []
    for key in sorted(grouped, key=lambda item: (item[0], item[1] or "", item[2])):
        observations = grouped[key]
        if len(observations) < MINIMUM_PRIVATE_SUPPORT:
            continue
        next_states = Counter(item["next_state"] for item in observations)
        outcomes = Counter(item["outcome"] for item in observations)
        cells.append(
            {
                "current_state": key[0],
                "previous_persona": key[1],
                "candidate_persona": key[2],
                "next_state_probabilities": round_distribution(STATES, next_states),
                "outcome_probabilities": round_distribution(OUTCOMES, outcomes),
            }
        )
    return {
        "model_version": "public-prior-v1",
        "provenance": PROVENANCE,
        "minimum_private_support": MINIMUM_PRIVATE_SUPPORT,
        "probability_increment": PROBABILITY_INCREMENT,
        "prior_strength": PRIOR_STRENGTH,
        "half_life_days": HALF_LIFE_DAYS,
        "cells": cells,
    }


def output_conflicts_with_database(db_path: Path, output_path: Path) -> bool:
    """Reject aliases that would overwrite the read-only source database."""
    if db_path.resolve() == output_path.resolve():
        return True
    try:
        return db_path.samefile(output_path)
    except OSError:
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        if output_conflicts_with_database(args.db, args.output):
            raise ValueError("--output must not resolve to the private database")
        prior = build_public_prior(args.db)
        args.output.write_text(json.dumps(prior, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, sqlite3.Error) as error:
        print(f"build_public_prior: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
