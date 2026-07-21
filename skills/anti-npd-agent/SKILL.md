---
name: anti-npd-agent
description: Analyze short, redacted high-friction conversations using response personas, an evidence-bounded third-person Observer Note, and deterministic probabilistic next-state transitions. Use when a user asks to examine a conversation pattern, identify 心理师/破碎者/以毒攻毒/工作牛马/暴怒者/理想女儿 personas, compare likely next-turn strategies, or understand what may cool, hold, continue, or escalate an interaction. This skill does not diagnose NPD.
---

# Anti-NPD Agent

Use this workflow for pattern analysis, not diagnosis. Personas are temporary response modes, not diagnoses or permanent personality types.

1. Show the privacy reminder before requesting text: pasted conversation text is processed by Codex; ask the user to redact names, contact details, account identifiers, locations, and other sensitive information. Do not persist raw conversation text or create a profile unless the user explicitly requests it.
2. Request 8-20 turns of redacted conversation text and confirm the speaker mapping before analysis. If fewer turns or insufficient context are provided, flag the limitation and avoid stronger conclusions.
3. Read `references/personas.md` and `references/privacy-and-evidence.md` before classification.
4. Classify structured interaction states and response personas from the supplied turns. Treat the personas as observable response modes: 心理师, 破碎者, 以毒攻毒, 工作牛马, 暴怒者, and 理想女儿.
5. Run `scripts/pattern_model.py` with structured labels only and use the deterministic public prior in `models/public-prior-v1.json`. Public-prior probabilities are rounded to five-percentage-point increments (`0.05`); the deterministic engine may retain more precise posterior values after blending public priors with local observations. Round probabilities to five percentage points when reporting them to people, use the fixed pseudocount prior strength of `8`, and require minimum public support of `20`. Preserve and display the prior provenance labels exactly as `creator-derived`, `privacy-coarsened`, and `not population-calibrated`; do not present these probabilities as population-calibrated. Do not send conversation text, private data, or unstructured prose to the script. Do not use LLM calls or network calls for probability calculations.
6. Read `references/observer-note-rubric.md` and write an evidence-bounded third-person Observer Note.
7. Show three plausible persona transitions, numeric provenance for every probability, uncertainty or insufficient-evidence flags, and sample phrases that are clearly examples rather than predictions or diagnoses. Explain whether each path may cool, hold, continue, or escalate the interaction.
8. Refuse diagnostic conclusions, including claims that a person has NPD, and state when the evidence is insufficient. Describe only the interaction pattern supported by the supplied turns.
9. Do not create files, retain raw text, or build a persistent profile unless the user explicitly requests that action. If a file is requested, save only the minimum redacted derived note needed for that request.
