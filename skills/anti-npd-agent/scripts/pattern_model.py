"""Deterministic transition ranking for structured interaction observations."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


BACKOFF_LEVELS = (
    "global_prior",
    "candidate",
    "state_candidate",
    "state_previous_candidate",
)

DEFAULT_UTILITY = {
    "cooled": 1.0,
    "held": 0.25,
    "continued": -0.5,
    "escalated": -1.0,
}

PUBLIC_PRIOR_STRENGTH = 8.0
MINIMUM_PRIVATE_SUPPORT = 20.0
REQUIRED_PUBLIC_PRIOR_PROVENANCE = [
    "creator-derived",
    "privacy-coarsened",
    "not population-calibrated",
]


def recency_weight(
    occurred_at: datetime | None, as_of: datetime, half_life_days: float = 7.0
) -> float:
    if occurred_at is None:
        return 1.0
    age_days = max(0.0, (as_of - occurred_at).total_seconds() / 86400)
    return 0.5 ** (age_days / half_life_days)


def evidence_level(effective_n: float) -> str:
    if effective_n < 3:
        return "very_limited"
    if effective_n < 8:
        return "emerging"
    return "established"


def marginal_interval(alpha_i: float, alpha_total: float) -> tuple[float, float]:
    mean = alpha_i / alpha_total
    variance = alpha_i * (alpha_total - alpha_i) / (
        alpha_total**2 * (alpha_total + 1)
    )
    radius = 1.96 * variance**0.5
    return max(0.0, mean - radius), min(1.0, mean + radius)


def blend_distribution(
    base: dict[str, float],
    local: dict[str, float],
    effective_n: float,
    prior_strength: float,
) -> dict[str, float]:
    lam = effective_n / (effective_n + prior_strength)
    return {key: lam * local[key] + (1 - lam) * base[key] for key in base}


def expected_utility(probabilities: dict[str, float], utility: dict[str, float]) -> float:
    return sum(probabilities[key] * utility[key] for key in utility)


def _parse_datetime(value: str | None) -> datetime | None:
    if value is None:
        return None
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed


def _normalize(values: dict[str, float]) -> dict[str, float]:
    total = sum(values.values())
    if total <= 0:
        raise ValueError("distribution has no positive probability")
    return {key: value / total for key, value in values.items()}


def _mean_distribution(cells: list[dict], name: str) -> dict[str, float]:
    if not cells:
        raise ValueError("public prior contains no matching cells")
    totals = {key: 0.0 for key in cells[0][name]}
    for cell in cells:
        for key in totals:
            totals[key] += cell[name][key]
    return _normalize(totals)


def _validate_public_prior(prior: dict, metadata: dict) -> None:
    for source in (prior, metadata):
        if source.get("prior_strength") != PUBLIC_PRIOR_STRENGTH:
            raise ValueError("public prior prior_strength must be 8")
        support = source.get("minimum_private_support")
        if (
            not isinstance(support, (int, float))
            or isinstance(support, bool)
            or support < MINIMUM_PRIVATE_SUPPORT
        ):
            raise ValueError("public prior minimum_private_support must be at least 20")
        if source.get("provenance") != REQUIRED_PUBLIC_PRIOR_PROVENANCE:
            raise ValueError("public prior provenance is required")


def _matches(level: str, item: dict, payload: dict, persona: str) -> bool:
    if level == "global_prior":
        return True
    if item["candidate_persona"] != persona:
        return False
    if level == "candidate":
        return True
    if item["current_state"] != payload["current_state"]:
        return False
    return level == "state_candidate" or item["previous_persona"] == payload["previous_persona"]


def _local_posterior(
    observations: list[dict],
    base: dict[str, float],
    label: str,
    as_of: datetime,
    half_life_days: float,
    prior_strength: float,
) -> tuple[dict[str, float], float]:
    counts = defaultdict(float)
    effective_n = 0.0
    for observation in observations:
        weight = recency_weight(_parse_datetime(observation["occurred_at"]), as_of, half_life_days)
        counts[observation[label]] += weight
        effective_n += weight
    posterior = {
        key: counts[key] + prior_strength * probability for key, probability in base.items()
    }
    return _normalize(posterior), effective_n


def compute_model(prior: dict, payload: dict) -> dict:
    """Return deterministically ranked candidate response modes from structured labels."""
    cells = prior.get("cells", prior.get("prior_cells", []))
    if not isinstance(cells, list) or not cells:
        raise ValueError("public prior must contain non-empty cells")
    as_of = _parse_datetime(payload["as_of"])
    if as_of is None:
        raise ValueError("as_of is required")
    metadata = payload.get("public_prior", {})
    _validate_public_prior(prior, metadata)
    prior_strength = PUBLIC_PRIOR_STRENGTH
    half_life_days = float(prior.get("half_life_days", metadata.get("half_life_days", 7)))
    if half_life_days <= 0:
        raise ValueError("half_life_days must be positive")

    candidates = []
    for persona in payload["candidate_personas"]:
        global_cells = [cell for cell in cells if _matches("global_prior", cell, payload, persona)]
        next_distribution = _mean_distribution(global_cells, "next_state_probabilities")
        outcome_distribution = _mean_distribution(global_cells, "outcome_probabilities")
        evidence_source = "global_prior"
        effective_n = 0.0

        for level in BACKOFF_LEVELS[1:]:
            observations = [
                observation
                for observation in payload["observations"]
                if _matches(level, observation, payload, persona)
            ]
            if not observations:
                continue
            matching_cells = [cell for cell in cells if _matches(level, cell, payload, persona)]
            local_base_cells = matching_cells or global_cells
            next_base = _mean_distribution(local_base_cells, "next_state_probabilities")
            outcome_base = _mean_distribution(local_base_cells, "outcome_probabilities")
            local_next, local_n = _local_posterior(
                observations, next_base, "next_state", as_of, half_life_days, prior_strength
            )
            local_outcome, _ = _local_posterior(
                observations, outcome_base, "outcome", as_of, half_life_days, prior_strength
            )
            if local_n > 0:
                next_distribution = blend_distribution(
                    next_distribution, local_next, local_n, prior_strength
                )
                outcome_distribution = blend_distribution(
                    outcome_distribution, local_outcome, local_n, prior_strength
                )
                evidence_source = level
                effective_n = local_n

        candidates.append(
            {
                "persona": persona,
                "next_state_probabilities": next_distribution,
                "outcome_probabilities": outcome_distribution,
                "expected_utility": expected_utility(outcome_distribution, DEFAULT_UTILITY),
                "evidence_source": evidence_source,
                "effective_sample_size": effective_n,
                "evidence_level": evidence_level(effective_n),
            }
        )

    candidates.sort(
        key=lambda candidate: (
            -candidate["expected_utility"],
            -candidate["effective_sample_size"],
            candidate["persona"],
        )
    )
    return {
        "schema_version": payload["schema_version"],
        "model_version": payload["model_version"],
        "as_of": payload["as_of"],
        "current_state": payload["current_state"],
        "candidates": candidates,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior", required=True, type=Path)
    args = parser.parse_args()
    try:
        payload = json.load(sys.stdin)
        prior = json.loads(args.prior.read_text(encoding="utf-8"))
        result = compute_model(prior, payload)
        json.dump(result, sys.stdout, ensure_ascii=False, sort_keys=True)
        sys.stdout.write("\n")
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        print(f"pattern_model: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
