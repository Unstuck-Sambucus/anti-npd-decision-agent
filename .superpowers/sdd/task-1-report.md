# Task 1 Report: Canonical Vocabulary and Data Contract

## Status

DONE_WITH_CONCERNS

## Scope

Implemented only Task 1 in the public `anti-npd-decision-agent` repository. The private NPD Decision Machine repository and database were not modified or accessed for implementation data.

## Files Delivered

- `pyproject.toml` with the requested Python project and pytest configuration.
- `shared/vocabulary.json` with the exact canonical states, personas, rankable personas, outcomes, and evidence levels.
- `shared/model-schema.json` using JSON Schema Draft 2020-12 definitions for `Observation`, `PriorCell`, `ModelInput`, `CandidateResult`, and `ModelResult`.
- `tests/fixtures/contracts/basic-transition.json` with the exact basic transition input values from the brief.
- `tests/python/test_contract_schema.py` with the requested schema-validation test.

The schema closes every object containing user or model data with `additionalProperties: false`, permits nullable `previous_persona` and `occurred_at`, and restricts `candidate_personas` and observation candidates to rankable personas. `非情绪性日常` remains present in the canonical persona vocabulary but is rejected from candidate lists.

## TDD Evidence

The test was added before the schema and fixture. The mandated command `python -m pytest tests/python/test_contract_schema.py -q` returned RED because this environment has no `python` executable. The equivalent `python3` command initially returned RED because pytest was not installed. After installing the declared dev dependencies, the schema test passed.

## Verification

Fresh final command:

```text
python3 -m pytest -p no:cacheprovider tests/python/test_contract_schema.py -q
1 passed in 0.04s
```

Additional checks passed:

- All three JSON files parse successfully.
- Direct schema validation rejects `非情绪性日常` in `candidate_personas`.
- `git diff --check` passed.
- The commit contains exactly the five requested Task 1 paths.

## Commit

`86e54ee define transition model contract`

## Concerns

The environment does not provide the brief's exact `python` command alias, and the initial RED run could not reach schema-file resolution until the declared test dependencies were installed. Final verification is clean under `python3` with pytest's cache plugin disabled to avoid an environment cache-permission warning.

## Task 1 Fix Report: Transition Contract Safeguards

### Fix Scope

Addressed the review findings without modifying the private NPD Decision Machine repository or database:

- Added required `public_prior` metadata to `ModelInput`, with exact provenance values and constants: `creator-derived`, `privacy-coarsened`, `not population-calibrated`, `minimum_private_support: 20`, `probability_increment: 0.05`, `prior_strength: 8`, and `half_life_days: 7`.
- Replaced the open-ended probability map with closed state and outcome map definitions. Only canonical keys are accepted and unknown keys are rejected.
- Added focused negative tests for unknown properties, non-nullable nulls, non-rankable candidate personas, invalid probability-map keys, and public-prior metadata invariants.

### TDD Appendix

Tests and the fixture were updated before the schema implementation. The required RED run was:

```text
python3 -m pytest -p no:cacheprovider tests/python/test_contract_schema.py -q
F.........                                                               [100%]
1 failed, 9 passed in 0.07s
```

The expected failure was the valid fixture being rejected because `public_prior` was an unexpected property under the old schema. After implementation, the same focused command returned:

```text
python3 -m pytest -p no:cacheprovider tests/python/test_contract_schema.py -q
..........                                                               [100%]
10 passed in 0.18s
```

### Fix Verification

- Full available pytest suite passed with the cache plugin disabled.
- `git diff --check` passed.
- Only the schema, contract fixture, focused tests, and this report were included in the fix commit; the unrelated untracked `.superpowers/` directory was not staged.

### Fix Commit

`tighten transition contract safeguards`

## Task 1 Second-Review Fix Report

### Fixes Applied

- Enforced `effective_sample_size >= 20` for `PriorCell` public-prior cells.
- Required every canonical state key and outcome key in the corresponding probability maps.
- Enforced exported probability values as `multipleOf: 0.05` for both map definitions.
- Reworked the invalid probability-map-key test to validate the `PriorCell` definition with its root definitions attached.
- Added negative coverage for every required public-prior metadata field and for missing keys in each probability map.

### TDD Appendix

The new and adjusted tests were written before the schema changes. The corrected RED run was:

```text
python3 -m pytest -p no:cacheprovider tests/python/test_contract_schema.py -q
....FFFFFF..........                                                     [100%]
6 failed, 14 passed in 0.09s
```

The six failures corresponded to the intended missing invariants: invalid map keys, under-supported prior cells, missing state keys, missing outcome keys, and non-five-percent values in each map.

After the schema implementation, the focused command returned:

```text
python3 -m pytest -p no:cacheprovider tests/python/test_contract_schema.py -q
....................                                                     [100%]
20 passed in 0.07s
```

### Scope

Only Task 1 contract/test files and this report were changed. The private NPD Decision Machine repository and database were not modified or accessed for implementation data.
