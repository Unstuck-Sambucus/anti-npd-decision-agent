# Privacy and Evidence Rules

## Before Text Collection

Before asking for conversation text, state that pasted text is processed by Codex and recommend redaction. Ask the user to remove names, contact details, account identifiers, locations, and other sensitive information before analysis. Request only the smallest redacted excerpt needed for the question.

Do not save raw conversation text by default. Do not create a persistent profile, file, memory, or record unless the user explicitly requests it. If they request a file, keep only the minimum redacted derived note needed for that request.

## Evidence Boundary

Keep public prior information separate from local observations. The public prior is a privacy-coarsened, creator-derived reference used by the deterministic script; it is not a finding about this conversation, a population estimate, or an individual profile. Local observations are limited to linguistic patterns visible in the redacted turns supplied for this analysis.

The public prior is explicitly `creator-derived`, `privacy-coarsened`, and `not population-calibrated`. Reported probabilities from it must be rounded to five-percentage-point increments (`0.05`). The deterministic engine uses a fixed public pseudocount prior strength of `8`; do not reinterpret or replace that value with a private sample count or an inferred calibration parameter.

Use evidence labels only when they are returned by successful engine output. Never invent, infer, rename, or upgrade an evidence label. If the script does not run successfully, do not make probability claims, provide numeric likelihoods, or imply model-backed ranking. Instead, describe only qualitative possibilities and say that the model output is unavailable.

## Diagnostic Boundary

Use this refusal wording when asked to diagnose: "I cannot determine whether anyone has NPD or any other diagnosis from a conversation sample. I can describe the visible interaction pattern and its limits."

Do not convert an observed response mode into a diagnosis, hidden motive, or permanent personality type. State uncertainty when the text is sparse or ambiguous.
