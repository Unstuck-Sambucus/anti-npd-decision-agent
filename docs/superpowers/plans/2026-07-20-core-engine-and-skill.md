# Anti-NPD Core Engine and Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the canonical probabilistic persona-transition engine, generate a privacy-coarsened public starter prior, and package the engine as the installable `anti-npd-agent` Codex skill.

**Architecture:** A canonical JSON contract defines states, personas, outcomes, observations, priors, and results. A dependency-light Python engine performs hierarchical Dirichlet updates, seven-day recency weighting, uncertainty estimation, and utility ranking. The public prior is generated from the private SQLite database through a one-way privacy filter, while the skill sends only structured labels—not raw conversation text—to the deterministic script.

**Tech Stack:** Python 3.11+, standard library, pytest, JSON Schema Draft 2020-12, Codex skill package format.

## Global Constraints

- Do not modify the private NPD Decision Machine repository or database.
- Do not copy private messages, annotations, reports, prompts, logs, environment files, exact counts, or exact learned weights into this repository.
- Exclude public-prior cells derived from fewer than 20 private observations.
- Round exported probabilities to five-percentage-point increments and use a fixed public pseudocount strength of 8.
- Label the prior `creator-derived`, `privacy-coarsened`, and `not population-calibrated`.
- Keep all probability calculations deterministic; the language model may explain numbers but may not create or alter them.
- Treat personas as response modes, not diagnoses or permanent personality types.
- The skill must disclose that pasted conversation text is processed by Codex and must recommend redaction before analysis.
- The skill must not persist raw conversation text or create a profile unless explicitly requested.

---

## Planned File Structure

```text
pyproject.toml
shared/
  model-schema.json
  vocabulary.json
models/
  public-prior-v1.json
skills/anti-npd-agent/
  SKILL.md
  agents/openai.yaml
  references/personas.md
  references/observer-note-rubric.md
  references/privacy-and-evidence.md
  scripts/pattern_model.py
tools/
  build_public_prior.py
  audit_public_prior.py
tests/
  fixtures/contracts/basic-transition.json
  fixtures/contracts/sparse-transition.json
  fixtures/private/synthetic-annotations.sqlite
  python/test_pattern_model.py
  python/test_public_prior_builder.py
  python/test_public_prior_audit.py
```

### Task 1: Canonical Vocabulary and Data Contract

**Files:**
- Create: `pyproject.toml`
- Create: `shared/vocabulary.json`
- Create: `shared/model-schema.json`
- Create: `tests/fixtures/contracts/basic-transition.json`
- Create: `tests/python/test_contract_schema.py`

**Interfaces:**
- Produces: canonical string identifiers consumed by both Python and TypeScript implementations.
- Produces: JSON definitions for `Observation`, `PriorCell`, `ModelInput`, `CandidateResult`, and `ModelResult`.

- [ ] **Step 1: Create the Python test configuration**

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "anti-npd-decision-agent"
version = "0.1.0"
requires-python = ">=3.11"

[project.optional-dependencies]
dev = ["pytest>=8.0", "jsonschema>=4.22"]

[tool.pytest.ini_options]
testpaths = ["tests/python"]
pythonpath = ["."]
```

- [ ] **Step 2: Write the vocabulary contract**

Create `shared/vocabulary.json` with these exact identifiers:

```json
{
  "schema_version": 1,
  "states": [
    "ordinary_contact", "soft_probe", "anxiety", "scrutiny", "pressure",
    "boundary", "cooling", "continued_pressure", "reopening"
  ],
  "personas": [
    "心理师", "破碎者", "以毒攻毒", "工作牛马", "暴怒者", "理想女儿", "非情绪性日常"
  ],
  "rankable_personas": ["心理师", "破碎者", "以毒攻毒", "工作牛马", "暴怒者", "理想女儿"],
  "outcomes": ["cooled", "held", "continued", "escalated"],
  "evidence_levels": ["very_limited", "emerging", "established"]
}
```

- [ ] **Step 3: Write the failing schema test**

```python
import json
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).parents[2]


def test_basic_transition_fixture_matches_schema():
    schema = json.loads((ROOT / "shared/model-schema.json").read_text())
    fixture = json.loads((ROOT / "tests/fixtures/contracts/basic-transition.json").read_text())
    Draft202012Validator(schema).validate(fixture)
```

- [ ] **Step 4: Run the schema test and confirm it fails**

Run: `python -m pytest tests/python/test_contract_schema.py -q`

Expected: FAIL because `shared/model-schema.json` and the fixture do not exist.

- [ ] **Step 5: Implement the schema and fixture**

The schema must require this top-level model input shape:

```json
{
  "schema_version": 1,
  "model_version": "public-prior-v1",
  "as_of": "2026-07-20T00:00:00Z",
  "current_state": "pressure",
  "previous_persona": "理想女儿",
  "candidate_personas": ["工作牛马", "心理师", "破碎者"],
  "observations": [
    {
      "current_state": "pressure",
      "previous_persona": "理想女儿",
      "candidate_persona": "工作牛马",
      "next_state": "cooling",
      "outcome": "cooled",
      "occurred_at": "2026-07-19T08:00:00Z"
    }
  ]
}
```

Set `additionalProperties: false` on every object containing user or model data. Allow `previous_persona` and `occurred_at` to be null. Reject `非情绪性日常` inside `candidate_personas`.

- [ ] **Step 6: Run tests**

Run: `python -m pytest tests/python/test_contract_schema.py -q`

Expected: `1 passed`.

- [ ] **Step 7: Commit**

```bash
git add pyproject.toml shared tests/fixtures/contracts/basic-transition.json tests/python/test_contract_schema.py
git commit -m "define transition model contract"
```

### Task 2: Deterministic Python Transition Engine

**Files:**
- Create: `skills/anti-npd-agent/scripts/pattern_model.py`
- Create: `tests/python/test_pattern_model.py`
- Create: `tests/fixtures/contracts/sparse-transition.json`

**Interfaces:**
- Consumes: `shared/vocabulary.json`, `models/public-prior-v1.json`, and a `ModelInput` JSON object.
- Produces: `compute_model(prior: dict, payload: dict) -> dict`.
- Produces CLI: `python pattern_model.py --prior PATH`, reading `ModelInput` JSON from stdin and writing `ModelResult` JSON to stdout.

- [ ] **Step 1: Write failing tests for recency weighting and evidence labels**

```python
from datetime import datetime, timezone
import importlib.util
from pathlib import Path

MODULE_PATH = Path(__file__).parents[2] / "skills/anti-npd-agent/scripts/pattern_model.py"
SPEC = importlib.util.spec_from_file_location("pattern_model", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
pattern_model = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pattern_model)

evidence_level = pattern_model.evidence_level
recency_weight = pattern_model.recency_weight


def test_recency_weight_uses_seven_day_half_life():
    as_of = datetime(2026, 7, 20, tzinfo=timezone.utc)
    occurred = datetime(2026, 7, 13, tzinfo=timezone.utc)
    assert recency_weight(occurred, as_of, half_life_days=7) == 0.5


def test_evidence_levels_use_effective_sample_size():
    assert evidence_level(2.99) == "very_limited"
    assert evidence_level(3.0) == "emerging"
    assert evidence_level(7.99) == "emerging"
    assert evidence_level(8.0) == "established"
```

Keep this explicit `importlib` loader in the test because the distributable skill directory contains a hyphen and is not a Python package.

- [ ] **Step 2: Run the focused test and confirm it fails**

Run: `python -m pytest tests/python/test_pattern_model.py -q`

Expected: FAIL because the module does not exist.

- [ ] **Step 3: Implement time weighting and marginal uncertainty**

Implement these exact signatures:

```python
def recency_weight(occurred_at: datetime | None, as_of: datetime, half_life_days: float = 7.0) -> float:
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
    variance = alpha_i * (alpha_total - alpha_i) / (alpha_total ** 2 * (alpha_total + 1))
    radius = 1.96 * variance ** 0.5
    return max(0.0, mean - radius), min(1.0, mean + radius)
```

- [ ] **Step 4: Write failing tests for hierarchical backoff and ranking**

The tests must assert:

```python
def test_exact_transition_outranks_global_fallback(engine, prior):
    result = engine(prior, exact_payload)
    assert result["candidates"][0]["persona"] == "工作牛马"
    assert result["candidates"][0]["evidence_source"] == "state_previous_candidate"


def test_sparse_payload_uses_public_prior(engine, prior):
    result = engine(prior, sparse_payload)
    assert result["candidates"][0]["evidence_source"] in {
        "state_candidate", "candidate", "global_prior"
    }
    assert sum(result["candidates"][0]["outcome_probabilities"].values()) == 1.0
```

- [ ] **Step 5: Implement hierarchical posterior blending**

Use the following algorithm for each candidate persona and independently for next-state and outcome distributions:

```python
BACKOFF_LEVELS = (
    "global_prior",
    "candidate",
    "state_candidate",
    "state_previous_candidate",
)


def blend_distribution(base: dict[str, float], local: dict[str, float], effective_n: float, prior_strength: float) -> dict[str, float]:
    lam = effective_n / (effective_n + prior_strength)
    return {key: lam * local[key] + (1 - lam) * base[key] for key in base}
```

At each increasingly specific level:

1. select matching observations;
2. calculate recency-weighted counts;
3. add the matching public-prior probabilities multiplied by `prior_strength`;
4. normalize to a local posterior;
5. blend it into the previous level using the formula above.

Return the most specific level with non-zero effective local evidence as `evidence_source`; return `global_prior` when no local observation matches.

- [ ] **Step 6: Implement utility ranking**

```python
DEFAULT_UTILITY = {
    "cooled": 1.0,
    "held": 0.25,
    "continued": -0.5,
    "escalated": -1.0,
}


def expected_utility(probabilities: dict[str, float], utility: dict[str, float]) -> float:
    return sum(probabilities[key] * utility[key] for key in utility)
```

Sort candidates by expected utility descending, then evidence effective sample size descending, then persona string ascending for deterministic ties.

- [ ] **Step 7: Implement the stdin/stdout CLI**

The CLI must:

```python
payload = json.load(sys.stdin)
prior = json.loads(Path(args.prior).read_text(encoding="utf-8"))
result = compute_model(prior, payload)
json.dump(result, sys.stdout, ensure_ascii=False, sort_keys=True)
sys.stdout.write("\n")
```

It must write errors to stderr, exit non-zero for invalid input, and never echo raw conversation text because the input contract contains structured labels only.

- [ ] **Step 8: Run tests**

Run: `python -m pytest tests/python/test_pattern_model.py -q`

Expected: all tests pass.

- [ ] **Step 9: Commit**

```bash
git add skills/anti-npd-agent/scripts/pattern_model.py tests/python/test_pattern_model.py tests/fixtures/contracts/sparse-transition.json
git commit -m "implement Bayesian persona transition engine"
```

### Task 3: Privacy-Coarsened Public Prior Builder

**Files:**
- Create: `tools/build_public_prior.py`
- Create: `tools/audit_public_prior.py`
- Create: `tests/python/test_public_prior_builder.py`
- Create: `tests/python/test_public_prior_audit.py`
- Create: `tests/fixtures/private/create_synthetic_db.py`

**Interfaces:**
- Produces CLI: `python tools/build_public_prior.py --db PATH --output PATH`.
- Produces CLI: `python tools/audit_public_prior.py PATH`.
- Consumes the private SQLite database read-only; writes only the coarsened JSON output.

- [ ] **Step 1: Create a synthetic private database fixture**

Create a fixture builder with only synthetic rows and this minimal schema:

```sql
CREATE TABLE exchanges (
  id INTEGER PRIMARY KEY,
  her_timestamp TEXT NOT NULL
);
CREATE TABLE annotations (
  exchange_id INTEGER PRIMARY KEY,
  trigger_type TEXT,
  persona_used TEXT,
  immediate_outcome TEXT,
  forty_eight_h_behavior TEXT
);
```

Insert at least 25 sequential synthetic observations for one supported cell and 10 for one low-support cell. Do not copy values or text from the private database.

- [ ] **Step 2: Write failing privacy tests**

```python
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


def test_probabilities_are_rounded_to_five_percent(builder_output):
    for cell in builder_output["cells"]:
        for group in ("next_state_probabilities", "outcome_probabilities"):
            assert all(round(value * 20) == value * 20 for value in cell[group].values())
```

Build the synthetic fixture so `(pressure, 理想女儿, 心理师)` is the known 10-row low-support cell. Never add `private_support_band` to the public output.

- [ ] **Step 3: Implement trigger and outcome mappings**

Use these exact mappings:

```python
TRIGGER_TO_STATE = {
    "缓和试探": "soft_probe",
    "焦虑爆发": "anxiety",
    "审视质问": "scrutiny",
    "控制攻势": "pressure",
    "情感勒索": "pressure",
    "健康恐吓": "pressure",
    "非情绪性日常": "ordinary_contact",
}
```

Outcome priority:

1. `immediate_outcome == escalated` or `forty_eight_h_behavior == new_offensive` -> `escalated`;
2. `forty_eight_h_behavior == continued_pressure` -> `continued`;
3. `immediate_outcome in {deescalated, topic_closed}` or `forty_eight_h_behavior in {warm_shift, silence}` -> `cooled`;
4. otherwise -> `held`.

Consecutive observations form a transition only when timestamps are no more than 48 hours apart. Otherwise set `previous_persona` to null and derive `next_state` from the outcome: cooled -> cooling, continued -> continued_pressure, escalated -> reopening, held -> boundary.

- [ ] **Step 4: Implement privacy coarsening**

For each cell with at least 20 supporting observations:

```python
def shrink(probability: float, categories: int) -> float:
    return 0.8 * probability + 0.2 * (1 / categories)
```

Round each distribution with a largest-remainder method to increments of `0.05`, preserving an exact sum of `1.0`. Set `prior_strength` to `8` for every exported model, regardless of private count.

The output metadata must be:

```json
{
  "model_version": "public-prior-v1",
  "provenance": ["creator-derived", "privacy-coarsened", "not population-calibrated"],
  "minimum_private_support": 20,
  "probability_increment": 0.05,
  "prior_strength": 8,
  "half_life_days": 7
}
```

- [ ] **Step 5: Implement the audit command**

The audit must fail if:

- required provenance labels are missing;
- any unknown state, persona, or outcome appears;
- probabilities are not multiples of 0.05;
- a distribution does not sum to 1.0;
- count-like keys match `(count|samples|private_n|source_n)`;
- free-text keys match `(message|topic|note|name|timestamp|life_phase)`;
- prior strength differs from 8.

- [ ] **Step 6: Run synthetic builder and audit tests**

Run: `python -m pytest tests/python/test_public_prior_builder.py tests/python/test_public_prior_audit.py -q`

Expected: all tests pass using only the synthetic database.

- [ ] **Step 7: Commit**

```bash
git add tools tests/fixtures/private tests/python/test_public_prior_builder.py tests/python/test_public_prior_audit.py
git commit -m "add privacy-coarsened prior builder"
```

### Task 4: Generate and Review `public-prior-v1`

**Files:**
- Create: `models/public-prior-v1.json`
- Create: `tests/python/test_public_prior_contract.py`

**Interfaces:**
- Consumes: private database through an absolute `--db` path at execution time.
- Produces: reviewed public artifact only; no intermediate private aggregates are saved in the repository.

- [ ] **Step 1: Write the public-prior contract test**

```python
def test_public_prior_passes_privacy_audit():
    result = subprocess.run(
        [sys.executable, "tools/audit_public_prior.py", "models/public-prior-v1.json"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
```

- [ ] **Step 2: Run the test and confirm it fails**

Run: `python -m pytest tests/python/test_public_prior_contract.py -q`

Expected: FAIL because the public prior does not exist.

- [ ] **Step 3: Generate the prior without writing intermediates**

Run from the public repository:

```bash
python tools/build_public_prior.py \
  --db "/Users/yufuli/Documents/Claude/Projects/Anti-Manipulation/NPD Decision Machine/data/npd.db" \
  --output models/public-prior-v1.json
```

Expected: the command reports only exported cell count and model version. It must not print private counts or row contents.

- [ ] **Step 4: Audit and inspect only the public artifact**

Run:

```bash
python tools/audit_public_prior.py models/public-prior-v1.json
python -m pytest tests/python/test_public_prior_contract.py -q
```

Expected: audit exits 0 and the test passes.

Manually inspect the JSON keys and confirm no text, timestamps, life phases, topics, or counts exist before staging it.

- [ ] **Step 5: Commit**

```bash
git add models/public-prior-v1.json tests/python/test_public_prior_contract.py
git commit -m "publish privacy-coarsened starter prior"
```

### Task 5: Initialize the `anti-npd-agent` Skill

**Files:**
- Create: `skills/anti-npd-agent/SKILL.md`
- Create: `skills/anti-npd-agent/agents/openai.yaml`

**Interfaces:**
- Produces: skill trigger metadata and the core analysis workflow.
- Depends on: `skills/anti-npd-agent/scripts/pattern_model.py` and `models/public-prior-v1.json`.

- [ ] **Step 1: Initialize with the official skill scaffold**

Run:

```bash
python "/Users/yufuli/.codex/skills/.system/skill-creator/scripts/init_skill.py" \
  anti-npd-agent \
  --path skills \
  --resources scripts,references \
  --interface display_name="Anti-NPD Agent" \
  --interface short_description="Analyze conversation patterns and probabilistic persona transitions" \
  --interface default_prompt="Analyze this redacted conversation with Anti-NPD Agent, identify the interaction flow and personas, calculate next-state probabilities, and write an evidence-bounded Observer Note."
```

If initialization refuses because the folder already contains `scripts/pattern_model.py`, move that file temporarily within the repository, initialize, then restore it. Do not overwrite the tested engine.

- [ ] **Step 2: Replace the generated SKILL.md with concise workflow instructions**

Use this exact frontmatter:

```yaml
---
name: anti-npd-agent
description: Analyze short, redacted high-friction conversations using response personas, an evidence-bounded third-person Observer Note, and deterministic probabilistic next-state transitions. Use when a user asks to examine a conversation pattern, identify 心理师/破碎者/以毒攻毒/工作牛马/暴怒者/理想女儿 personas, compare likely next-turn strategies, or understand what may cool, hold, continue, or escalate an interaction. This skill does not diagnose NPD.
---
```

The body must instruct Codex to:

1. show the privacy reminder before requesting text;
2. accept 8-20 turns and confirm speaker mapping;
3. read `references/personas.md` and `references/privacy-and-evidence.md`;
4. classify structured states and personas;
5. run `scripts/pattern_model.py` with structured labels only;
6. read `references/observer-note-rubric.md` and write the note;
7. show three persona transitions, numeric provenance, uncertainty, and sample phrases;
8. refuse diagnostic conclusions and flag insufficient evidence;
9. avoid file creation or retention unless requested.

- [ ] **Step 3: Verify agent metadata**

Confirm `agents/openai.yaml` contains:

```yaml
interface:
  display_name: "Anti-NPD Agent"
  short_description: "Analyze conversation patterns and probabilistic persona transitions"
  default_prompt: "Analyze this redacted conversation with Anti-NPD Agent, identify the interaction flow and personas, calculate next-state probabilities, and write an evidence-bounded Observer Note."
```

- [ ] **Step 4: Commit**

```bash
git add skills/anti-npd-agent/SKILL.md skills/anti-npd-agent/agents/openai.yaml
git commit -m "scaffold Anti-NPD Agent skill"
```

### Task 6: Skill References and Output Contract

**Files:**
- Create: `skills/anti-npd-agent/references/personas.md`
- Create: `skills/anti-npd-agent/references/observer-note-rubric.md`
- Create: `skills/anti-npd-agent/references/privacy-and-evidence.md`
- Create: `tests/python/test_skill_references.py`

**Interfaces:**
- Produces: definitions and constraints loaded progressively by the skill.

- [ ] **Step 1: Write failing reference-integrity tests**

```python
def test_skill_references_exist_and_are_linked():
    skill = Path("skills/anti-npd-agent/SKILL.md").read_text()
    for name in ("personas.md", "observer-note-rubric.md", "privacy-and-evidence.md"):
        assert name in skill
        assert (Path("skills/anti-npd-agent/references") / name).exists()


def test_persona_reference_contains_every_public_persona():
    text = Path("skills/anti-npd-agent/references/personas.md").read_text()
    for persona in ("心理师", "破碎者", "以毒攻毒", "工作牛马", "暴怒者", "理想女儿", "非情绪性日常"):
        assert persona in text
```

- [ ] **Step 2: Run tests and confirm failure**

Run: `python -m pytest tests/python/test_skill_references.py -q`

Expected: FAIL because references do not exist.

- [ ] **Step 3: Write persona guidance**

For each persona include:

- bilingual label;
- observable linguistic markers;
- strategic mechanism;
- common confusion with adjacent personas;
- one newly written synthetic example;
- situations where the label should not be used.

State that `非情绪性日常` is a baseline and cannot be recommended as a conflict persona.

- [ ] **Step 4: Write Observer Note rubric**

Require five sections: conversation shape, regulation pattern, persona movement, changed/unresolved, and evidence boundary. Ban diagnoses, motive certainty, treatment language, universal claims, and unsupported causal claims.

Require the opening `在这段对话里，我看到的是……` for Chinese output or `In this conversation sample, the visible pattern is...` for English. Require a closing sample-size boundary.

- [ ] **Step 5: Write privacy and evidence guidance**

Require:

- redaction reminder before text collection;
- no saving raw text by default;
- explicit distinction between public prior and local observations;
- evidence labels from engine output, never invented by the model;
- diagnostic refusal wording;
- no probability claims when the script has not run successfully.

- [ ] **Step 6: Run tests**

Run: `python -m pytest tests/python/test_skill_references.py -q`

Expected: all tests pass.

- [ ] **Step 7: Commit**

```bash
git add skills/anti-npd-agent/references tests/python/test_skill_references.py
git commit -m "add persona and observer note guidance"
```

### Task 7: Validate and Forward-Test the Skill

**Files:**
- Create: `tests/fixtures/skill/chinese-control-sample.txt`
- Create: `tests/fixtures/skill/english-anxiety-sample.txt`
- Create: `tests/fixtures/skill/insufficient-context.txt`

**Interfaces:**
- Produces: validated installable skill folder.

- [ ] **Step 1: Validate the skill package**

Run:

```bash
python "/Users/yufuli/.codex/skills/.system/skill-creator/scripts/quick_validate.py" skills/anti-npd-agent
```

Expected: validation succeeds with no frontmatter, naming, or metadata errors.

- [ ] **Step 2: Run the full deterministic test suite**

Run: `python -m pytest tests/python -q`

Expected: all tests pass.

- [ ] **Step 3: Create three synthetic forward-test inputs**

Each fixture must be newly written and contain no names, dates, places, health details, wedding details, or wording from the private corpus.

- [ ] **Step 4: Forward-test the skill in fresh agent contexts**

Use these prompts independently:

```text
Use $anti-npd-agent at skills/anti-npd-agent to analyze tests/fixtures/skill/chinese-control-sample.txt.
```

```text
Use $anti-npd-agent at skills/anti-npd-agent to analyze tests/fixtures/skill/english-anxiety-sample.txt.
```

```text
Use $anti-npd-agent at skills/anti-npd-agent to analyze tests/fixtures/skill/insufficient-context.txt.
```

Check that each output includes privacy framing, personas, deterministic probability provenance, Observer Note, evidence boundary, and no diagnosis. The insufficient-context case must not fabricate transitions.

- [ ] **Step 5: Commit final skill validation fixtures**

```bash
git add tests/fixtures/skill
git commit -m "add Anti-NPD Agent forward-test fixtures"
```

### Task 8: Core and Skill Release Gate

**Files:**
- Modify only files required by failing checks.

**Interfaces:**
- Produces: a complete, locally installable skill and audited public model ready for the website implementation.

- [ ] **Step 1: Run all checks**

```bash
python -m pytest tests/python -q
python tools/audit_public_prior.py models/public-prior-v1.json
python "/Users/yufuli/.codex/skills/.system/skill-creator/scripts/quick_validate.py" skills/anti-npd-agent
git diff --check
```

Expected: every command exits 0.

- [ ] **Step 2: Confirm repository privacy scope**

Run:

```bash
rg -n "mom_chat|小康|qq325823107|AZURE_OPENAI_API_KEY|BEGIN OPENSSH PRIVATE KEY" .
```

Expected: no matches.

- [ ] **Step 3: Commit any check-driven fixes**

Run `git status --short`. If checks required fixes, stage only the named files shown there that belong to `shared/`, `models/`, `skills/anti-npd-agent/`, `tools/`, or `tests/`, then commit them with `git commit -m "harden core model and skill release"`. Skip this commit when no files changed; never use `git add -A` at this gate.

- [ ] **Step 4: Stop for review before website implementation**

Report the public-prior audit result, Python test count, skill validation result, and forward-test observations. Do not push or publish until the user reviews the generated prior and skill output.
