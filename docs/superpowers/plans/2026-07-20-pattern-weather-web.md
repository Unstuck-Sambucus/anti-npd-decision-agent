# Pattern Weather Web Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and deploy the bilingual, browser-local Pattern Weather application on top of the audited public prior and canonical transition fixtures produced by the core-engine plan.

**Architecture:** A Preact single-page application parses a short dialogue, asks the user to confirm states and personas, runs a pure TypeScript implementation of the canonical Bayesian transition contract, renders an evidence-bounded Observer Note, and exports safe-to-share probability artifacts. IndexedDB stores optional local observations; no backend or API key is required.

**Tech Stack:** TypeScript 5+, Vite, Preact, Vitest, Testing Library, Playwright, IndexedDB, GitHub Pages.

## Global Constraints

- Complete `2026-07-20-core-engine-and-skill.md` first.
- The TypeScript engine must match Python contract fixtures exactly within `1e-9` before UI work proceeds.
- Raw conversation text remains inside the browser and is excluded from share exports by default.
- No analytics, remote fonts, trackers, third-party scripts, or optional AI calls in the initial release.
- The language model never supplies numeric probabilities.
- Use Chinese as the default locale and ship complete English strings in the same release.
- Present personas as temporary response modes, not diagnoses or permanent personality types.
- Show public-prior version, local evidence weight, evidence level, and uncertainty with every recommendation.

---

## Planned File Structure

```text
index.html
package.json
vite.config.ts
tsconfig.json
playwright.config.ts
src/
  app/App.tsx
  domain/types.ts
  domain/vocabulary.ts
  probability/engine.ts
  probability/intervals.ts
  probability/prior.ts
  storage/database.ts
  storage/export.ts
  conversation/parse.ts
  conversation/heuristics.ts
  observer/generateNote.ts
  privacy/assertSafeExport.ts
  i18n/en.ts
  i18n/zh.ts
  ui/ConversationEntry.tsx
  ui/LabelReview.tsx
  ui/ObserverNote.tsx
  ui/PatternMap.tsx
  ui/PersonaTransitionCard.tsx
  ui/SharePanel.tsx
  styles/tokens.css
  styles/app.css
tests/web/
  setup.ts
  contract.test.ts
  storage.test.ts
  parser.test.ts
  observer.test.ts
  export.test.ts
tests/e2e/
  onboarding.spec.ts
  privacy.spec.ts
.github/workflows/pages.yml
```

### Task 1: Scaffold the Static Preact Application

**Files:**
- Create: `package.json`
- Create: `tsconfig.json`
- Create: `vite.config.ts`
- Create: `index.html`
- Create: `src/main.tsx`
- Create: `src/app/App.tsx`
- Create: `tests/web/smoke.test.tsx`

**Interfaces:**
- Produces: `npm run dev`, `npm test`, `npm run build`, and `npm run typecheck`.

- [ ] **Step 1: Initialize dependencies**

Create `package.json` with:

```json
{
  "name": "pattern-weather",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc --noEmit && vite build",
    "typecheck": "tsc --noEmit",
    "test": "vitest run",
    "test:watch": "vitest",
    "test:e2e": "playwright test"
  },
  "dependencies": {
    "preact": "^10.26.0"
  },
  "devDependencies": {
    "@playwright/test": "^1.52.0",
    "@testing-library/preact": "^3.2.4",
    "@types/node": "^22.0.0",
    "@preact/preset-vite": "^2.10.0",
    "fake-indexeddb": "^6.0.0",
    "jsdom": "^26.0.0",
    "typescript": "^5.7.0",
    "vite": "^6.0.0",
    "vitest": "^3.0.0"
  }
}
```

- [ ] **Step 2: Write a failing smoke test**

```tsx
import { render, screen } from "@testing-library/preact";
import { describe, expect, it } from "vitest";
import { App } from "../../src/app/App";

describe("App", () => {
  it("shows the Pattern Weather identity and privacy promise", () => {
    render(<App />);
    expect(screen.getByText("关系气象图")).toBeTruthy();
    expect(screen.getByText(/文字默认只保存在这个浏览器/)).toBeTruthy();
  });
});
```

- [ ] **Step 3: Run and confirm failure**

Run: `npm install && npm test -- tests/web/smoke.test.tsx`

Expected: FAIL because the application files do not exist.

- [ ] **Step 4: Implement the minimal app shell**

`App.tsx` must render the Chinese product name, English subtitle, local-privacy statement, and an empty five-section shell: Conversation, Observer Note, Pattern, Next Turn, Share. The engine may compute before the narrative renders, but the visible section order follows the design spec.

Configure `vite.config.ts` with Preact and Vitest's `jsdom` environment. Point `test.setupFiles` to `tests/web/setup.ts`; initially that file only imports Testing Library cleanup support, and Task 3 adds the IndexedDB shim.

- [ ] **Step 5: Run checks**

Run:

```bash
npm test -- tests/web/smoke.test.tsx
npm run typecheck
npm run build
```

Expected: all commands pass and `dist/index.html` exists.

- [ ] **Step 6: Commit**

```bash
git add package.json package-lock.json tsconfig.json vite.config.ts index.html src/main.tsx src/app/App.tsx tests/web/smoke.test.tsx
git commit -m "scaffold Pattern Weather web app"
```

### Task 2: TypeScript Contract and Probability Parity

**Files:**
- Create: `src/domain/types.ts`
- Create: `src/domain/vocabulary.ts`
- Create: `src/probability/prior.ts`
- Create: `src/probability/intervals.ts`
- Create: `src/probability/engine.ts`
- Create: `tests/web/contract.test.ts`

**Interfaces:**
- Consumes: `shared/vocabulary.json`, `models/public-prior-v1.json`, and `tests/fixtures/contracts/*.json`.
- Produces: `computeModel(prior: PublicPrior, input: ModelInput): ModelResult`.

- [ ] **Step 1: Define exact TypeScript types**

```ts
export type InteractionState =
  | "ordinary_contact" | "soft_probe" | "anxiety" | "scrutiny" | "pressure"
  | "boundary" | "cooling" | "continued_pressure" | "reopening";

export type Persona = "心理师" | "破碎者" | "以毒攻毒" | "工作牛马" | "暴怒者" | "理想女儿" | "非情绪性日常";
export type RankablePersona = Exclude<Persona, "非情绪性日常">;
export type Outcome = "cooled" | "held" | "continued" | "escalated";

export interface Observation {
  current_state: InteractionState;
  previous_persona: Persona | null;
  candidate_persona: Persona;
  next_state: InteractionState;
  outcome: Outcome;
  occurred_at: string | null;
}
```

Define `PublicPrior`, `ModelInput`, `CandidateResult`, and `ModelResult` with snake_case JSON field names matching the Python output exactly.

- [ ] **Step 2: Write parity tests using canonical fixtures**

Each contract fixture must include an `expected_result` generated by the Python engine. Test:

```ts
expect(computeModel(prior, fixture.input)).toEqual(fixture.expected_result);
```

For floating fields, use a recursive comparator with tolerance `1e-9`; compare ranking order and evidence-source strings exactly.

- [ ] **Step 3: Run and confirm failure**

Run: `npm test -- tests/web/contract.test.ts`

Expected: FAIL because the TypeScript engine does not exist.

- [ ] **Step 4: Port the deterministic algorithm**

Implement the same formulas and sort order as Python:

```ts
export function recencyWeight(occurredAt: string | null, asOf: string, halfLifeDays = 7): number {
  if (occurredAt === null) return 1;
  const ageDays = Math.max(0, (Date.parse(asOf) - Date.parse(occurredAt)) / 86_400_000);
  return 0.5 ** (ageDays / halfLifeDays);
}

export function expectedUtility(p: Record<Outcome, number>, utility: Record<Outcome, number>): number {
  return (Object.keys(utility) as Outcome[]).reduce((sum, key) => sum + p[key] * utility[key], 0);
}
```

Port hierarchical blending and marginal intervals without adding an alternative implementation or third-party statistics library.

- [ ] **Step 5: Run parity tests**

Run:

```bash
npm test -- tests/web/contract.test.ts
python -m pytest tests/python/test_pattern_model.py -q
```

Expected: both suites pass.

- [ ] **Step 6: Commit**

```bash
git add src/domain src/probability tests/web/contract.test.ts tests/fixtures/contracts
git commit -m "add TypeScript transition engine parity"
```

### Task 3: Browser-Local Storage and Model Adaptation

**Files:**
- Create: `src/storage/database.ts`
- Create: `tests/web/setup.ts`
- Create: `tests/web/storage.test.ts`

**Interfaces:**
- Produces: `saveConversation`, `listObservations`, `deleteAllLocalData`, `exportLocalBackup`, and `importLocalBackupPreview`.

- [ ] **Step 1: Write failing storage tests**

Test that observations persist, deletion clears them, invalid imports do not replace existing data, and display preferences are stored separately from conversation content.

```ts
it("does not replace data when import validation fails", async () => {
  await saveConversation(validConversation);
  await expect(importLocalBackupPreview({ schema_version: 99 })).rejects.toThrow();
  expect(await listObservations()).toHaveLength(validConversation.observations.length);
});
```

- [ ] **Step 2: Run and confirm failure**

Run: `npm test -- tests/web/storage.test.ts`

Expected: FAIL because storage functions do not exist.

- [ ] **Step 3: Implement versioned IndexedDB storage**

Use native IndexedDB with database name `pattern-weather`, version `1`, and object stores:

- `conversations`, keyed by generated UUID;
- `observations`, keyed by generated UUID and indexed by `occurred_at`;
- `model_metadata`, keyed by `model_version`.

Store locale and theme only in LocalStorage. Do not store API keys or derived share cards.

Add `import "fake-indexeddb/auto";` to `tests/web/setup.ts` so storage tests use the same IndexedDB API without changing production code.

- [ ] **Step 4: Run tests**

Run: `npm test -- tests/web/storage.test.ts`

Expected: all tests pass under jsdom with a test IndexedDB shim configured only for tests.

- [ ] **Step 5: Commit**

```bash
git add src/storage/database.ts tests/web/setup.ts tests/web/storage.test.ts package.json package-lock.json vite.config.ts
git commit -m "add private browser storage"
```

### Task 4: Conversation Parsing and Label Review

**Files:**
- Create: `src/conversation/parse.ts`
- Create: `src/conversation/heuristics.ts`
- Create: `src/ui/ConversationEntry.tsx`
- Create: `src/ui/LabelReview.tsx`
- Create: `tests/web/parser.test.ts`

**Interfaces:**
- Produces: `parseConversation(text: string) -> ParsedTurn[]`.
- Produces: editable `ConfirmedConversation` passed to the probability engine and Observer Note generator.

- [ ] **Step 1: Write failing parser tests**

Cover Chinese timestamped lines, plain `Speaker: text` lines, blank lines, continuation lines, and unsupported single-speaker input.

```ts
expect(parseConversation("A: 你最近好吗？\nB: 还好，在忙。"))
  .toEqual([
    { speaker: "A", text: "你最近好吗？", occurred_at: null },
    { speaker: "B", text: "还好，在忙。", occurred_at: null }
  ]);
```

- [ ] **Step 2: Run and confirm failure**

Run: `npm test -- tests/web/parser.test.ts`

Expected: FAIL because parser files do not exist.

- [ ] **Step 3: Implement conservative parsing**

Require two identified speakers before analysis. Preserve text in memory for display but pass only confirmed labels to `computeModel`. Never infer a timestamp when none is supplied.

- [ ] **Step 4: Implement lightweight suggestions**

Heuristics may suggest states using visible structural cues such as repeated questions, absolute phrasing, short practical deferrals, and explicit boundaries. Every suggestion must be marked `unconfirmed` until the user selects it.

Do not implement clinical dictionaries, sentiment scores, or hidden-intent labels.

- [ ] **Step 5: Implement review UI**

For each relevant turn show state, primary persona, optional blend, next state, and outcome controls. Include one-click persona definitions and a skip option for ordinary contact.

- [ ] **Step 6: Run tests and commit**

```bash
npm test -- tests/web/parser.test.ts
git add src/conversation src/ui/ConversationEntry.tsx src/ui/LabelReview.tsx tests/web/parser.test.ts
git commit -m "add conversation parsing and label review"
```

### Task 5: Evidence-Bounded Observer Note

**Files:**
- Create: `src/observer/generateNote.ts`
- Create: `src/ui/ObserverNote.tsx`
- Create: `tests/web/observer.test.ts`

**Interfaces:**
- Produces: `generateObserverNote(conversation: ConfirmedConversation, result: ModelResult, locale: "zh" | "en") -> ObserverNote`.

- [ ] **Step 1: Write failing Observer Note tests**

Assert that Chinese notes begin with `在这段对话里`, name observed persona transitions, identify unresolved endings when present, include the exact turn count, and contain no banned claims such as `她就是`, `人格障碍`, `一定会`, or `证明了`.

- [ ] **Step 2: Run and confirm failure**

Run: `npm test -- tests/web/observer.test.ts`

Expected: FAIL because the generator does not exist.

- [ ] **Step 3: Implement deterministic note assembly**

Build five sections from confirmed data:

```ts
export interface ObserverNote {
  conversation_shape: string;
  regulation_pattern: string;
  persona_movement: string;
  changed_and_unresolved: string;
  evidence_boundary: string;
}
```

Use bounded templates selected by observed sequences. Do not use raw message text, infer motives, or insert probabilities not present in `ModelResult`.

- [ ] **Step 4: Render the note**

Show the narrative before the detailed probability table, but label the probability engine as the calculation source. Provide a visible `Based on N confirmed turns` footer.

- [ ] **Step 5: Run tests and commit**

```bash
npm test -- tests/web/observer.test.ts
git add src/observer src/ui/ObserverNote.tsx tests/web/observer.test.ts
git commit -m "add evidence-bounded Observer Note"
```

### Task 6: Pattern Map and Persona Transition Recommendations

**Files:**
- Create: `src/ui/PatternMap.tsx`
- Create: `src/ui/PersonaTransitionCard.tsx`
- Modify: `src/app/App.tsx`
- Create: `tests/web/recommendations.test.tsx`

**Interfaces:**
- Consumes: `ModelResult`.
- Produces: three ranked persona transitions and an accessible transition diagram.

- [ ] **Step 1: Write failing recommendation tests**

Assert that cards show previous -> candidate persona, expected utility, cooled/held/continued/escalated distribution, interval, evidence level, evidence source, model version, and a caution when evidence is very limited.

- [ ] **Step 2: Run and confirm failure**

Run: `npm test -- tests/web/recommendations.test.tsx`

Expected: FAIL because recommendation components do not exist.

- [ ] **Step 3: Implement persona cards**

Render three cards in engine ranking order. Keep the raw probabilities visible and never relabel expected utility as a win rate. Use persona-specific visual tokens but retain readable contrast and text labels.

- [ ] **Step 4: Implement an accessible SVG transition map**

Render current state at left, candidate personas in the center, and likely next states at right. Encode probability through line width and percentage labels; never rely on color alone. Include an equivalent table for screen readers and narrow screens.

- [ ] **Step 5: Integrate the full flow**

Wire Conversation -> Label Review -> Observer Note -> Pattern -> Next Turn. Compute `ModelResult` once after label confirmation and pass that immutable result to both narrative and numeric views. Disable calculation until required labels are confirmed; sparse local evidence still calculates using the public prior.

- [ ] **Step 6: Run tests and commit**

```bash
npm test -- tests/web/recommendations.test.tsx
git add src/app/App.tsx src/ui/PatternMap.tsx src/ui/PersonaTransitionCard.tsx tests/web/recommendations.test.tsx
git commit -m "show probabilistic persona transitions"
```

### Task 7: Safe Probability and Share-Card Export

**Files:**
- Create: `src/storage/export.ts`
- Create: `src/ui/SharePanel.tsx`
- Create: `src/privacy/assertSafeExport.ts`
- Create: `tests/web/export.test.ts`

**Interfaces:**
- Produces: `buildSafeTransitionExport(result, metadata) -> SafeTransitionExport`.
- Produces: `buildLocalBackup(conversation, observations) -> LocalBackup`.

- [ ] **Step 1: Write failing privacy export tests**

```ts
it("safe export excludes text and identifiers", () => {
  const output = JSON.stringify(buildSafeTransitionExport(result, metadata));
  expect(output).not.toContain("raw_text");
  expect(output).not.toContain("speaker_name");
  expect(output).not.toContain("conversation");
  expect(output).toContain("public-prior-v1");
});
```

- [ ] **Step 2: Run and confirm failure**

Run: `npm test -- tests/web/export.test.ts`

Expected: FAIL because export functions do not exist.

- [ ] **Step 3: Implement two visually distinct exports**

Safe transition export includes only state, personas, distributions, intervals, utility, evidence, model version, local effective weight, and generated timestamp.

Construct it from an explicit allowlist into a new object. `assertSafeExport` recursively rejects unknown keys and any keys containing `text`, `name`, `speaker`, `conversation`, `message`, `topic`, or `timestamp` except the single allowlisted `generated_at` field. Do not attempt to sanitize a copy of the conversation object.

Local backup may include raw text and must require a confirmation checkbox reading `This backup contains the conversation text I entered` before download.

- [ ] **Step 4: Implement share card rendering**

Generate an SVG card from the safe export, then allow SVG or PNG download. The card must show `Pattern Weather`, the persona shift, probabilities, uncertainty, and `not a diagnosis`; it must not include conversation excerpts.

- [ ] **Step 5: Run tests and commit**

```bash
npm test -- tests/web/export.test.ts
git add src/storage/export.ts src/ui/SharePanel.tsx src/privacy/assertSafeExport.ts tests/web/export.test.ts
git commit -m "add privacy-safe probability export"
```

### Task 8: Bilingual Copy, Privacy Controls, and Accessibility

**Files:**
- Create: `src/i18n/zh.ts`
- Create: `src/i18n/en.ts`
- Create: `src/styles/tokens.css`
- Create: `src/styles/app.css`
- Modify: `src/app/App.tsx`
- Create: `tests/web/i18n.test.ts`

**Interfaces:**
- Produces complete `zh` and `en` message dictionaries with identical keys.

- [ ] **Step 1: Write failing locale parity test**

```ts
expect(Object.keys(zh).sort()).toEqual(Object.keys(en).sort());
```

Also test that both locales contain the privacy statement, non-diagnostic boundary, evidence-level explanations, and local-data deletion confirmation.

- [ ] **Step 2: Implement copy and visual system**

Use an intentional weather-map direction with CSS variables, responsive layout, keyboard-visible focus, reduced-motion support, and no remote assets. Chinese remains the initial locale; changing language persists only the locale key.

- [ ] **Step 3: Implement local deletion**

Provide `Erase all local data`, show the exact number of saved conversations, require confirmation, call `deleteAllLocalData`, and verify the UI returns to onboarding.

- [ ] **Step 4: Run checks and commit**

```bash
npm test -- tests/web/i18n.test.ts tests/web/storage.test.ts
npm run typecheck
git add src/i18n src/styles src/app/App.tsx tests/web/i18n.test.ts
git commit -m "add bilingual privacy-first interface"
```

### Task 9: End-to-End Privacy and GitHub Pages Deployment

**Files:**
- Create: `playwright.config.ts`
- Create: `tests/e2e/onboarding.spec.ts`
- Create: `tests/e2e/privacy.spec.ts`
- Create: `.github/workflows/pages.yml`
- Modify: `vite.config.ts`

**Interfaces:**
- Produces: deployable static `dist/` and GitHub Pages workflow.

- [ ] **Step 1: Write onboarding E2E test**

Test the full synthetic flow: load app, paste 8-20 turns, map speakers, confirm labels, calculate, read Observer Note, compare three personas, and download safe JSON.

- [ ] **Step 2: Write privacy E2E test**

Intercept all browser requests. Assert that no request after initial static asset loading contains message text and that safe export omits all entered phrases. Verify erase-all removes IndexedDB records.

- [ ] **Step 3: Configure GitHub Pages base path**

```ts
export default defineConfig({
  plugins: [preact()],
  base: "/anti-npd-decision-agent/",
});
```

- [ ] **Step 4: Add Pages workflow**

Use `actions/checkout`, `actions/setup-node`, `npm ci`, `npm test`, `npm run build`, `actions/upload-pages-artifact`, and `actions/deploy-pages`. Grant only `contents: read`, `pages: write`, and `id-token: write`.

- [ ] **Step 5: Run the release suite**

```bash
npm test
npm run typecheck
npm run build
npm run test:e2e
python -m pytest tests/python -q
python tools/audit_public_prior.py models/public-prior-v1.json
git diff --check
```

Expected: all commands exit 0.

- [ ] **Step 6: Commit**

```bash
git add playwright.config.ts tests/e2e .github/workflows/pages.yml vite.config.ts
git commit -m "prepare Pattern Weather GitHub Pages release"
```

- [ ] **Step 7: Stop for user review before publishing**

Open the built site locally, inspect desktop and mobile layouts, show the user one synthetic Observer Note and safe transition card, and obtain approval before pushing or enabling GitHub Pages.
