# Plan a short-form edit as one canonical plan checked against EDL and transcript

Method · `method:plan-a-short-form-edit-as-one-canonical-plan-checked-against-edl-and-transcript`

Keep one editable plan file in edited-timeline seconds (scenes, layouts, captions, inserts) derived from the cut list and word timings, and validate it in code before rendering.

- Source: https://github.com/nateherkai/hyperframes-student-kit/blob/10511e5af86fc47756ea89803b397422e2d89284/.claude/skills/short-form-edit/references/plan-schema.md
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/nateherkai/herk-edit-kit)
- Also called: plan.json, reel edit plan, short-form edit

## When to use

Talking-head footage must become a reel or Short with motion graphics, B-roll and captions.

## Decide

First decide the reason to stay in the first three seconds; only then plan effects. Quantise cuts to 1/fps but keep word timings precise.

## Inputs

Source video, transcript with word times, the edit decision list, optional reference reel.

## Method

Probe the source, transcribe, cut silences and mistakes into an EDL, then write plan.json with scenes and layouts on the edited timeline (source-prefixed fields for source time). Draft three openings and an animatic before polish. Validate: fps sane, scenes contiguous, words mapped through the EDL, assets exist, no footage scene reused. Render each aspect ratio and run the encoded-final gates.

## Expected artifact

plan.json, the rendered reel per aspect, and a gate report.

## Check

validate-plan and validate-footage pass; gates pass on the encoded file.

## Failure clue

Captions drift after cuts because word times were not remapped through the EDL; the same B-roll appears twice.

## Provenance

nateherkai/hyperframes-student-kit .agents/skills/short-form-edit/SKILL.md, references/plan-schema.md, scripts/validate-plan.mjs

## Links

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`): method:plan-a-short-form-edit-as-one-canonical-plan-checked-against-edl-and-transcript provenance names 'nateherkai hyperframes student kit'
- uses [Short-form reason-to-stay and encoded-final gates](../verifier/short-form-reason-to-stay-and-encoded-final-gates.md) (`verifier:short-form-reason-to-stay-and-encoded-final-gates`): method:plan-a-short-form-edit-as-one-canonical-plan-checked-against-edl-and-transcript decision names 'first three seconds'
