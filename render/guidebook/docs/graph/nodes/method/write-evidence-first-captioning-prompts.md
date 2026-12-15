# Write evidence-first captioning and VQA prompts

Method · `method:write-evidence-first-captioning-prompts`

Every auto-labelling prompt states its input scope, visible-evidence-only policy, explicit unknown option, compact length and time grounding, so captions and answers stay usable as training labels.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/cdf-auto-labeling/references/prompt-authoring/prompt-patterns.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: VQA evidence, anti-fabrication captions, auto-labeling prompts, dense video caption prompt

## When to use

Writing a caption, dense video caption or VQA prompt whose answers become labels or evidence.

## Decide

Classify the prompt type first (still image, video window, VQA, text aggregation) and apply that type's rules.

## Inputs

Prompt type, the media unit, the parser fields expected downstream.

## Method

Name the input scope (one still, one time window, whole clip). Allow only visible evidence: no causes, intent, fault, identities or protected attributes. Give an explicit unclear/unknown option. Keep captions to one or two sentences. For video, ask for early/middle/late comparison and separate static layout from observed change; cite track IDs only when readable on the subject. Use structured fields only when the parser needs them.

## Expected artifact

A prompt file plus question bank that yields short, grounded labels.

## Check

Sampled outputs contain no invented identities or causes; unknown appears when evidence is weak; parser extracts the expected field.

## Failure clue

Captions describe motion for a still image; answers guess instead of saying not visible.

## Provenance

NVIDIA/skills skills/cdf-auto-labeling/references/prompt-authoring/prompt-patterns.md @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:write-evidence-first-captioning-prompts provenance names 'nvidia skills'
