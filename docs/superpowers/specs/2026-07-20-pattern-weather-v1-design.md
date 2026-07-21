# Pattern Weather V1 Design

## Purpose

Pattern Weather is a privacy-first communication pattern navigator for recurring high-friction relationships. It helps a person describe a handful of recent interactions, see a probabilistic map of what tends to happen next, and compare several memorable response personas without diagnosing either person or claiming certainty.

V1 is intentionally small: a new user should be able to enter five observations, understand one recurring loop, compare three persona strategies, and export a sanitized pattern card in under five minutes.

## Product Boundary

V1 accepts only manually entered observations and synthetic examples. It does not accept transcript files, connect to WeChat, create accounts, or operate a server-side data store.

The private NPD Decision Machine is an inspiration for the product structure only. The public repository must not contain or derive its defaults from private messages, annotations, reports, prompts, databases, logs, environment files, learned weights, or distinctive aggregate statistics.

## Positioning and Language

The product uses neutral, non-clinical language. It does not use NPD, manipulation detector, mother, diagnosis, abuse classification, or claims about another person's intent.

Working name:

- English: Pattern Weather
- Chinese: 关系气象图

The initial repository slug contains `anti-npd`, but that wording is treated as an implementation detail. It does not appear in the product name, page metadata, interface copy, examples, generated cards, or public description. The repository may be renamed later without changing the application.

Core framing: a weather forecast for communication patterns, paired with a small cast of response personas. Probabilities describe observed transitions, not truths about a person.

The personas are strategy archetypes, not personality types. A user can move between them from one interaction to the next. The interface consistently says "response mode" or "persona used in this turn" and never labels the user as permanently being one of them.

The interface is bilingual, with Chinese as the initial default and English available from the first release.

## User Flow

1. Choose a relationship type: parent, partner, colleague, friend, or custom.
2. Start with a synthetic walkthrough or create a blank local profile.
3. Enter 5-10 observations. Each observation contains:
   - their message or a short paraphrase;
   - my response and the persona used;
   - what happened next;
   - an optional timestamp.
4. Assign or confirm neutral state and action labels.
5. View a pattern map with transition probabilities and uncertainty.
6. Compare three persona options for the current situation.
7. Export a sanitized card containing labels and probabilities, never raw text by default.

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

## Classification

V1 must function without an API key. The default experience uses manual selection supported by lightweight browser-side heuristics. The app may suggest a label, but the user confirms it before the observation updates the model.

Optional AI classification is deferred until after the initial V1 release. When added, it must sit behind a clear consent boundary. Users provide their own compatible API key, held in memory for the current session only. Before a request is sent, the interface states that the selected text will leave the device. AI mode remains off by default and is never required for the core experience.

## Privacy and Safety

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

## Interface

V1 is a single-page experience with four lightweight sections:

1. **Observe**: add or edit recent interactions.
2. **Pattern**: view a small state-transition map and confidence indicators.
3. **Next Turn**: compare three persona cards with sample phrasing, estimated outcomes, and uncertainty.
4. **Share**: export a sanitized visual card or local JSON backup.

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
- `ui`: onboarding, observation entry, pattern map, response comparison, share card
- `privacy`: redaction checks and optional-AI consent boundary

## Error Handling

- Invalid imports are rejected without replacing existing local data.
- Imports are validated and previewed before confirmation.
- Sparse data produces an explicit insufficient-evidence state.
- Missing timestamps disable recency weighting for those observations rather than inventing dates.
- Optional AI failure returns the user to manual tagging without losing their entry.
- Browser storage failure allows an immediate JSON download before continuing in memory-only mode.

## Testing

The probability engine receives deterministic unit tests covering priors, posterior updates, recency decay, uncertainty intervals, and ranking stability.

Privacy tests confirm that share cards exclude raw text and names, local deletion removes stored profiles, imports cannot inject unsupported fields, and the default application makes no network requests containing observation data.

Browser-level tests cover onboarding, five-observation entry, correction of suggested labels, pattern rendering, response comparison, export/import, and full local deletion.

## V1 Non-Goals

- transcript or WeChat upload
- automatic personal-model training from private archives
- accounts, social feeds, or shared aggregate learning
- clinical or personality diagnosis
- certainty about another person's intent
- server-side message storage
- publishing private aggregate weights

## V2 Boundary

A later private mode may add transcript ingestion, automatic segmentation, personalized AI classification, longitudinal reports, and encrypted local or cloud storage. Those features must remain a separate privacy surface and must not silently expand V1.

## Release Criteria

V1 is ready when:

- a first-time user completes the experience in under five minutes;
- the app works without an API key or backend;
- all observation data remains local by default;
- probability outputs include uncertainty and evidence quality;
- three persona strategies can be compared for a current state;
- a share card contains no raw message text by default;
- automated tests verify probability calculations and privacy boundaries;
- the deployed repository contains no material copied from the private project.
