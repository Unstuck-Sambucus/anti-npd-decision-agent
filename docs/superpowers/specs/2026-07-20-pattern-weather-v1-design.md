# Pattern Weather V1 Design

## Purpose

Pattern Weather is a privacy-first communication pattern navigator for recurring high-friction relationships. It helps a person enter one short conversation, receive a calm third-person observation of its flow, see a probabilistic map of what may happen next, and compare several memorable response personas without diagnosing either person or claiming certainty.

V1 is intentionally small: a new user should be able to enter roughly 8-20 conversational turns, understand the interaction pattern visible in that sample, compare three persona strategies, and export a sanitized pattern card in under five minutes.

## Product Boundary

V1 accepts only manually entered observations and synthetic examples. It does not accept transcript files, connect to WeChat, create accounts, or operate a server-side data store.

The private NPD Decision Machine is an inspiration for the product structure only. The public repository must not contain or derive its defaults from private messages, annotations, reports, prompts, databases, logs, environment files, learned weights, or distinctive aggregate statistics.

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
5. Receive a third-person Observer Note describing what is presented in this conversation flow.
6. View a compact pattern map with transition probabilities and uncertainty.
7. Compare three persona options for the next turn.
8. Optionally save the conversation as a local observation. One or two days of saved samples begin adapting the local weights.
9. Export a sanitized card containing the Observer Note, labels, and probabilities, never raw conversation text by default.

## Observer Note

The Observer Note is the central output of V1. It uses a psychologist-adjacent observational voice: emotionally literate, specific, and structurally curious, but never clinical, diagnostic, or authoritative.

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

V1 uses a transparent Bayesian state-transition model rather than model fine-tuning.

For each current state and primary persona, the app stores local outcome counts. Synthetic prior counts prevent extreme conclusions from one or two observations. Each new observation updates the posterior distribution locally.

The interface reports probability ranges rather than false precision, for example: `estimated cooling probability: 48-67%`. It shows an evidence label such as very limited, emerging, or established, based on effective sample size.

Recent observations receive more weight through exponential decay. The default half-life is seven days, with a control that lets users favor recent change or stable history.

Persona ranking uses an explicit expected-utility score calculated from the posterior outcome probabilities. The default utility favors cooling and holding without presenting the result as advice or certainty. Users can inspect how the score was calculated.

The Observer Note and probability engine share the same confirmed structured labels, but remain separate modules. A note-generation failure must not prevent calculation of the pattern map, and probability changes must remain inspectable independently of the prose.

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
5. Run the bundled deterministic probability script when sufficient structured observations are available.
6. Produce the evidence-bounded Observer Note.
7. Present three persona options for the next turn with probabilities, uncertainty, and cautions.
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

`SKILL.md` remains concise. Detailed persona definitions, prose constraints, and privacy rules live in references that are loaded only when needed. The deterministic script accepts structured JSON and returns posterior probabilities, uncertainty, evidence quality, and ranked personas; it never receives or stores raw conversation text.

The skill and website share a versioned domain schema and probability behavior. They may have different interfaces, but the same structured input must produce the same numeric result.

The skill is installable directly from the public GitHub repository through the Codex skill installer. Its default prompt is bilingual and immediately asks for a redacted short conversation, so installation does not require configuring a separate application or API key.

## Privacy and Safety

For the Pattern Weather website:

- All observations and learned counts remain in browser storage.
- There is no user account, backend database, or message-text analytics.
- The user can erase all local data in one action.
- Import and export use an inspectable JSON format.
- Exported pattern cards omit raw messages and names by default.
- No private-project data or learned weights enter the public repository.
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
3. **Pattern**: view a small state-transition map and confidence indicators.
4. **Next Turn**: compare three persona cards with sample phrasing, estimated outcomes, and uncertainty.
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
- `storage`: local persistence, export, import, deletion, migrations
- `classification`: manual flow and optional browser heuristics
- `observer-note`: deterministic evidence-bounded prose assembled from confirmed labels
- `ui`: onboarding, conversation entry, Observer Note, pattern map, persona comparison, share card
- `privacy`: redaction checks and optional-AI consent boundary

The repository also contains the distributable `skills/anti-npd-agent` package. Shared schemas and probability fixtures are copied or generated from one canonical source during release so website and skill results cannot silently drift.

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

The probability engine receives deterministic unit tests covering priors, posterior updates, recency decay, uncertainty intervals, and ranking stability.

Observer Note tests use fixed structured conversations and verify sequence accuracy, persona references, evidence-boundary wording, avoidance of unsupported motive claims, and stable output for the same input.

Skill validation checks frontmatter, triggering language, agent metadata, reference links, and the bundled probability script. Forward tests cover Chinese and English prompts, incomplete conversations, emotionally loaded excerpts, insufficient evidence, and explicit requests for diagnosis.

Cross-surface contract tests verify that the website engine and skill script return matching probabilities for the same sanitized fixtures.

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
- presenting the Anti-NPD Agent brand as a clinical diagnostic claim

## V2 Boundary

A later private mode may add transcript ingestion, automatic segmentation, personalized AI classification, longitudinal reports, and encrypted local or cloud storage. Those features must remain a separate privacy surface and must not silently expand V1.

## Release Criteria

V1 is ready when:

- a first-time user completes the experience in under five minutes;
- the Pattern Weather website works without an API key or backend;
- all observation data remains local by default;
- an 8-20 turn conversation produces a concise evidence-bounded Observer Note;
- probability outputs include uncertainty and evidence quality;
- three persona strategies can be compared for a current state;
- a share card contains no raw message text by default;
- automated tests verify probability calculations and privacy boundaries;
- the deployed repository contains no material copied from the private project;
- the Anti-NPD Agent skill validates and produces the same numeric results as the website for shared fixtures;
- both surfaces communicate their distinct privacy boundaries before analyzing conversation text.
