# Pattern Weather V1 Design

## Purpose

Pattern Weather is a privacy-first probabilistic persona-transition navigator for recurring high-friction relationships. It helps a person enter one short conversation, estimate how different persona shifts may change the next interaction state, receive a calm third-person observation of the flow, and compare several memorable response strategies without diagnosing either person or claiming certainty.

V1 is intentionally small: a new user should be able to enter roughly 8-20 conversational turns, understand the interaction pattern visible in that sample, compare three persona strategies, and export a sanitized pattern card in under five minutes.

## Product Thesis

The deterministic probability engine is the product core. The Observer Note makes the result emotionally legible, but it never creates or alters numeric probabilities.

The product hierarchy is:

1. probabilistic persona-transition engine;
2. recommended next persona and a sample phrase;
3. evidence-bounded Observer Note;
4. pattern visualization and sanitized export;
5. local adaptation from one or two days of additional observations.

The central question is not merely `Which persona is best?` It is:

> Given the current interaction state, the persona I have been using, and the evidence available, how might switching to each candidate persona change the distribution of what happens next?

## Product Boundary

V1 accepts only manually entered observations and synthetic examples. It does not accept transcript files, connect to WeChat, create accounts, or operate a server-side data store.

The private NPD Decision Machine informs the product structure and may inform a privacy-coarsened starter prior. The public repository must not contain private messages, annotations, reports, prompts, databases, logs, environment files, exact learned weights, exact sample counts, or distinctive fine-grained statistics. The only permitted derivative is the reviewed public prior defined below.

## Product Surfaces and Positioning

The public project has two coordinated surfaces that share the same persona taxonomy, Observer Note rubric, probability model, and evidence boundaries:

1. **Pattern Weather / 关系气象图**: the browser-local visual product for the broadest audience.
2. **Anti-NPD Agent**: an installable Codex skill for users who prefer to paste a short conversation and receive the analysis conversationally.

The browser product uses neutral, non-clinical language. The skill deliberately uses `NPD` as a memorable brand hook, but neither surface diagnoses NPD, determines whether another person has a personality disorder, or claims certainty about another person's intent.

Working name:

- English: Pattern Weather
- Chinese: 关系气象图

The repository slug `anti-npd-decision-agent` aligns with the skill brand. Browser-facing page metadata and generated cards use Pattern Weather rather than Anti-NPD Agent.

Core framing: a weather forecast for communication patterns, paired with a small cast of response personas. Probabilities describe observed transitions, not truths about a person.

The personas are strategy archetypes, not personality types. A user can move between them from one interaction to the next. The interface consistently says "response mode" or "persona used in this turn" and never labels the user as permanently being one of them.

The interface is bilingual, with Chinese as the initial default and English available from the first release.

The Anti-NPD Agent description always includes this boundary:

> A communication-pattern analysis agent for identifying interaction flows, response personas, and possible next-step dynamics. It does not diagnose NPD or determine whether another person has a personality disorder.

## User Flow

1. Choose a relationship type: parent, partner, colleague, friend, or custom.
2. Start with a synthetic walkthrough or create a blank local profile.
3. Enter or paste one short conversation of roughly 8-20 turns and identify the two speakers.
4. Review suggested flow-state labels and select the persona used in each user turn. Browser-side heuristics may suggest labels, but the user confirms them.
5. View the current interaction state and persona path.
6. Compare three candidate persona transitions with next-state probabilities and uncertainty.
7. Receive a third-person Observer Note describing what is presented in the conversation flow and what the probabilistic model can and cannot support.
8. Optionally save the conversation as a local observation. One or two days of saved samples begin adapting the local weights.
9. Export a sanitized card containing the Observer Note, labels, and probabilities, never raw conversation text by default.

## Observer Note

The Observer Note is the primary narrative output of V1. It uses a psychologist-adjacent observational voice: emotionally literate, specific, and structurally curious, but never clinical, diagnostic, or authoritative.

It reports only what can reasonably be observed within the submitted sample. It does not generalize ten sentences into a permanent relationship diagnosis. Every note begins with a scope marker such as: `在这段对话里，我看到的是……` and ends with an evidence marker such as: `这是基于 14 个对话回合的暂时观察，不代表整段关系。`

The note is assembled from confirmed states, persona selections, turn order, repetition, response timing when available, and observed outcomes. It contains five short sections:

1. **Conversation shape**: the visible sequence, such as soft contact -> scrutiny -> explanation -> temporary cooling.
2. **Emotional regulation pattern**: who appears to increase, hold, redirect, or lower the interaction temperature, described without assigning motive.
3. **Persona movement**: which response personas appeared and whether the user switched or blended modes.
4. **What changed and what stayed unresolved**: the immediate ending versus the issue that remained open.
5. **Evidence boundary**: sample size, missing context, and confidence level.

The writing should feel like a concise human observation rather than a metrics dump. A synthetic example might read:

> 在这 12 个回合里，开场是普通询问，但在信息没有立即补全后，互动很快进入了审视。你先用了理想女儿维持连接，随后切换到破碎者澄清事实。这个切换托住了局面，却没有让原来的问题真正关闭。对话最后降温了，但更像暂时停靠，而不是达成共识。这只是对当前样本的观察，证据仍然有限。

The public repository uses newly written synthetic examples only. It does not reuse wording, story details, statistics, or interpretations from the private relationship report.

## Vocabulary

### Interaction States

- ordinary contact
- soft probe
- anxiety
- scrutiny
- pressure
- boundary
- cooling
- continued pressure
- reopening

### Response Personas

The public product keeps the original memorable Chinese labels and adds plain-language bilingual subtitles:

- `心理师` / Reflective Guide: asks a question that redirects attention toward the underlying feeling or concern.
- `破碎者` / Reality Breaker: corrects the frame with concise facts and practical reality.
- `以毒攻毒` / Strategic Mirror: reuses the other person's language or logic to expose or redirect the frame.
- `工作牛马` / Busy Deflector: lowers emotional oxygen through a practical pause, delay, or limited availability.
- `暴怒者` / Hard Boundary: states a cold, compressed boundary without extended argument.
- `理想女儿` / Ideal Daughter: uses structured warmth, reassurance, and relational continuity.

`非情绪性日常` / Everyday Mode is a neutral baseline for ordinary banter, logistics, and low-stakes contact. It is shown in history but is not ranked as a conflict-response persona.

A turn may have one primary persona and one optional blend. Probability calculations use the primary persona in V1; blends are preserved for display and future modeling.

### Outcomes

- cooled
- held
- continued
- escalated

These labels remain editable so users can correct a poor classification.

## Probability Model

V1 uses a transparent Bayesian persona-conditioned state-transition model rather than model fine-tuning.

Each modeled observation contains:

- current interaction state;
- persona used in the preceding user turn, when available;
- candidate persona used in the current user turn;
- observed next interaction state;
- simplified outcome: cooled, held, continued, or escalated;
- timestamp, when available.

The primary quantity is:

```text
P(next_state, outcome | current_state, previous_persona, candidate_persona)
```

This supports recommendations such as `理想女儿 -> 心理师` under anxiety or `理想女儿 -> 工作牛马` under a control offensive. The application does not publish one universal persona sequence because the recommended shift depends on the current interaction state.

Sparse data uses a documented backoff hierarchy:

1. current state + previous persona + candidate persona;
2. current state + candidate persona;
3. candidate persona across states;
4. global public prior.

Each level uses Dirichlet smoothing. The engine blends levels according to effective sample size rather than abruptly switching from one table to another.

The interface reports probability ranges rather than false precision, for example: `estimated cooling probability: 48-67%`. It shows an evidence label such as very limited, emerging, or established, based on effective sample size.

Recent observations receive more weight through exponential decay. The default half-life is seven days, with a control that lets users favor recent change or stable history. Missing timestamps remain valid but receive no recency adjustment.

Persona ranking uses an explicit expected-utility score calculated from the posterior outcome probabilities. The default utility weights are versioned and visible: cooled `+1.0`, held `+0.25`, continued `-0.5`, and escalated `-1.0`. These are product defaults, not clinical values. Users can inspect both the outcome distribution and the calculation behind the ranking.

The Observer Note and probability engine share the same confirmed structured labels, but remain separate modules. A note-generation failure must not prevent calculation of the pattern map, and probability changes must remain inspectable independently of the prose.

The language model may classify text, explain a result, and draft sample wording. It must never invent, revise, or interpolate probabilities. Numeric results come only from the deterministic engine.

## Public Starter Prior

V1 ships with a versioned public prior at `models/public-prior-v1.json`. It provides a useful cold start while keeping the original private corpus out of the repository.

The prior may be informed by broad patterns observed in the original model, but it is privacy-coarsened before publication:

- no raw messages, paraphrases, topics, timestamps, life phases, names, or relationship events;
- no exact private sample counts;
- no cells derived from fewer than 20 private observations;
- probabilities rounded to five-percentage-point increments;
- extreme values shrunk toward a neutral distribution;
- a fixed public pseudocount strength rather than the original counts;
- metadata labeling it `creator-derived`, `privacy-coarsened`, and `not population-calibrated`.

Example structure:

```json
{
  "model_version": "public-prior-v1",
  "prior_strength": 8,
  "utility": {
    "cooled": 1.0,
    "held": 0.25,
    "continued": -0.5,
    "escalated": -1.0
  },
  "cells": [
    {
      "current_state": "pressure",
      "previous_persona": "理想女儿",
      "candidate_persona": "工作牛马",
      "next_state_probabilities": {
        "cooling": 0.45,
        "boundary": 0.30,
        "continued_pressure": 0.20,
        "reopening": 0.05
      },
      "outcome_probabilities": {
        "cooled": 0.45,
        "held": 0.30,
        "continued": 0.20,
        "escalated": 0.05
      }
    }
  ]
}
```

The example values above are illustrative and are not copied from the private model.

Each user's posterior is calculated locally from the public prior plus their recency-weighted observations. Personal posterior weights remain local unless the user explicitly exports them.

The initial release bundles the prior with the website and skill so both work offline and remain auditable. GCS is deferred. The model loader uses a versioned interface so a later release may optionally fetch signed, read-only prior updates from GCS without making remote availability a V1 dependency.

## Probability Export

Users can export a sanitized transition artifact containing:

- current interaction state;
- previous persona;
- candidate persona rankings;
- next-state and outcome probability distributions;
- public-prior version;
- number and effective weight of local observations;
- evidence-quality label;
- uncertainty ranges;
- utility calculation;
- generated timestamp.

Raw conversation text, names, topic details, and private labels are excluded by default. A separate local backup export may contain user-entered text, but it is visually distinguished from the safe-to-share transition export and requires explicit confirmation.

## Classification

V1 must function without an API key. The default experience uses manual selection supported by lightweight browser-side heuristics. The app may suggest a label, but the user confirms it before the observation updates the model. The initial Observer Note is generated locally from deterministic prose templates and confirmed structured labels.

Optional AI classification is deferred until after the initial V1 release. When added, it must sit behind a clear consent boundary. Users provide their own compatible API key, held in memory for the current session only. Before a request is sent, the interface states that the selected text will leave the device. AI mode remains off by default and is never required for the core experience.

## Anti-NPD Agent Skill

The technical skill name is `anti-npd-agent`; the display name is `Anti-NPD Agent`.

The skill triggers when a user asks to analyze a short conversation, identify response personas, produce a third-person relationship-pattern observation, compare next-turn strategies, or estimate likely interaction transitions.

Its default workflow is:

1. Display a concise privacy reminder and suggest removing names, addresses, employers, medical identifiers, and other identifying details.
2. Accept roughly 8-20 pasted conversation turns or a structured list of observations.
3. Confirm speaker mapping and flag missing ending or outcome context.
4. Identify interaction states and persona movements.
5. Run the bundled deterministic probability script for all recommendations, using the public prior when local evidence is sparse.
6. Produce the evidence-bounded Observer Note.
7. Present three persona transitions for the next turn with probabilities, uncertainty, evidence source, and cautions.
8. Avoid writing files, retaining text, or creating a local profile unless the user explicitly asks.

The skill package lives in the same public repository:

```text
skills/anti-npd-agent/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── personas.md
│   ├── observer-note-rubric.md
│   └── privacy-and-evidence.md
└── scripts/
    └── pattern_model.py
```

`SKILL.md` remains concise. Detailed persona definitions, prose constraints, and privacy rules live in references that are loaded only when needed. The deterministic script accepts structured JSON plus the versioned public prior and returns posterior probabilities, uncertainty, evidence quality, transition provenance, and ranked personas; it never receives or stores raw conversation text.

The skill and website share a versioned domain schema and probability behavior. They may have different interfaces, but the same structured input must produce the same numeric result.

The skill is installable directly from the public GitHub repository through the Codex skill installer. Its default prompt is bilingual and immediately asks for a redacted short conversation, so installation does not require configuring a separate application or API key.

## Privacy and Safety

For the Pattern Weather website:

- All observations and learned counts remain in browser storage.
- There is no user account, backend database, or message-text analytics.
- The user can erase all local data in one action.
- Import and export use an inspectable JSON format.
- Exported pattern cards omit raw messages and names by default.
- No private-project data or exact learned weights enter the public repository; only the reviewed privacy-coarsened prior is permitted.
- Starter data and examples are newly written synthetic material.
- No third-party scripts receive observation text.
- Static hosting uses a restrictive content security policy where supported.
- Optional AI calls require per-session disclosure and explicit activation.

The two surfaces have different privacy boundaries, stated prominently before input:

- **Pattern Weather website**: conversation text remains inside the browser by default.
- **Anti-NPD Agent skill**: pasted text is sent to Codex for analysis. The skill prompts for redaction, limits analysis to the supplied excerpt, and does not save raw text automatically.

## Interface

V1 is a single-page experience with five lightweight sections:

1. **Conversation**: enter a short dialogue and confirm speakers, states, personas, and outcome.
2. **Observer Note**: read a concise third-person account of the visible interaction flow.
3. **Pattern**: view the persona-conditioned state-transition map and confidence indicators.
4. **Next Turn**: compare three persona-transition cards with sample phrasing, estimated outcomes, evidence source, and uncertainty.
5. **Share**: export a sanitized visual card or local JSON backup.

The visual direction is calm and non-clinical, with weather-map cues, soft directional movement, and plain-language uncertainty. The persona cards provide the eye-catching, expressive layer: each has a distinct symbol, color, and short voice example without turning the surrounding interface into a therapy dashboard or red-alert system.

## Architecture

The public application is a separate repository deployed as a static site, initially through GitHub Pages.

Recommended stack:

- TypeScript
- Vite
- Preact for the component UI
- IndexedDB for observations and learned counts behind a versioned storage adapter
- LocalStorage only for non-sensitive display preferences such as language and theme
- pure TypeScript probability engine with no network dependency
- deterministic synthetic fixtures for tests and onboarding

Modules are isolated by responsibility:

- `domain`: states, personas, outcomes, and observation schema
- `probability`: priors, decay, posterior calculation, uncertainty, ranking
- `models`: versioned privacy-coarsened public prior and metadata
- `storage`: local persistence, export, import, deletion, migrations
- `classification`: manual flow and optional browser heuristics
- `observer-note`: deterministic evidence-bounded prose assembled from confirmed labels
- `ui`: onboarding, conversation entry, Observer Note, pattern map, persona comparison, share card
- `privacy`: redaction checks and optional-AI consent boundary

The repository also contains the distributable `skills/anti-npd-agent` package. Shared schemas, public-prior fixtures, and probability test cases are copied or generated from one canonical source during release so website and skill results cannot silently drift.

## Error Handling

- Invalid imports are rejected without replacing existing local data.
- Imports are validated and previewed before confirmation.
- Sparse data produces an explicit insufficient-evidence state.
- Missing timestamps disable recency weighting for those observations rather than inventing dates.
- An incomplete conversation can still produce a note, but the note explicitly names missing ending or outcome context.
- Conflicting labels produce neutral language rather than forcing one interpretation.
- Optional AI failure returns the user to manual tagging without losing their entry.
- Browser storage failure allows an immediate JSON download before continuing in memory-only mode.

## Testing

The probability engine receives deterministic unit tests covering prior loading, hierarchical backoff, Dirichlet updates, recency decay, uncertainty intervals, utility scoring, and ranking stability.

Observer Note tests use fixed structured conversations and verify sequence accuracy, persona references, evidence-boundary wording, avoidance of unsupported motive claims, and stable output for the same input.

Skill validation checks frontmatter, triggering language, agent metadata, reference links, and the bundled probability script. Forward tests cover Chinese and English prompts, incomplete conversations, emotionally loaded excerpts, insufficient evidence, and explicit requests for diagnosis.

Cross-surface contract tests verify that the website engine and skill script return matching probabilities, evidence sources, and persona rankings for the same sanitized fixtures.

Privacy tests confirm that share cards exclude raw text and names, local deletion removes stored profiles, imports cannot inject unsupported fields, and the default application makes no network requests containing observation data.

Browser-level tests cover onboarding, short-conversation entry, correction of suggested labels, Observer Note generation, pattern rendering, persona comparison, export/import, and full local deletion.

## V1 Non-Goals

- transcript or WeChat upload
- automatic personal-model training from private archives
- accounts, social feeds, or shared aggregate learning
- clinical or personality diagnosis
- certainty about another person's intent
- server-side message storage
- publishing private aggregate weights
- publishing exact private sample counts or uncoarsened transition cells
- presenting the Anti-NPD Agent brand as a clinical diagnostic claim

## V2 Boundary

A later private mode may add transcript ingestion, automatic segmentation, personalized AI classification, longitudinal reports, and encrypted local or cloud storage. Those features must remain a separate privacy surface and must not silently expand V1.

## Release Criteria

V1 is ready when:

- a first-time user completes the experience in under five minutes;
- the Pattern Weather website works without an API key or backend;
- all Pattern Weather website observation data remains local by default;
- an 8-20 turn conversation produces a concise evidence-bounded Observer Note;
- probability outputs include uncertainty and evidence quality;
- every recommendation identifies the public-prior version and local evidence used;
- three persona strategies can be compared for a current state;
- a safe-to-share transition export contains probabilities but no raw conversation text;
- a share card contains no raw message text by default;
- automated tests verify probability calculations and privacy boundaries;
- the deployed repository contains no material copied from the private project;
- the Anti-NPD Agent skill validates and produces the same numeric results as the website for shared fixtures;
- both surfaces communicate their distinct privacy boundaries before analyzing conversation text.
