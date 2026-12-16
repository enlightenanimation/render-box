# Subordinate a VLM judge to deterministic hard gates

Method · `method:subordinate-a-vlm-judge-to-deterministic-hard-gates`

Ask a vision model only about renders that already passed pixel hard gates, sample it several times and take the median, treat spread as uncertainty, remap its scores by calibration, and stop the correction loop at a fixed iteration ceiling.

- Source: https://github.com/jangtrinh/design-os-3d-blender/blob/0805b60822e51cf01a7ad76672dcf973db614c99/.claude/skills/img2threejs/forge/stage4_review/vlm_gate.py
- First published 2026-09-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/jangtrinh/design-os-3d-blender)
- Also called: bounded correction loop, calibrate judge on labeled pairs, self-consistency voting judge, vlm gate

## When to use

An automated render-review-fix loop uses a vision model to judge likeness.

## Decide

Never query the model on a render that failed a hard gate; promote the evaluator from report-only to hard gate only after it separates a labelled good/bad corpus.

## Inputs

Render and reference pair, deterministic ensemble result, labelled corpus of known-good and known-bad pairs.

## Method

Run deterministic gates first; if they pass, sample the VLM N times, take the median and flag high spread as a probe; map raw scores through a calibration fitted on the corpus; feed defects to the next pass; after each iteration ask a pure stop-policy function whether to stop (target met, stalled, regressing, or hard ceiling reached).

## Expected artifact

Per-iteration evaluation records and a stop decision with its reason.

## Check

On the corpus every known-good passes and every known-bad is rejected; the loop never exceeds max iterations.

## Failure clue

A confident model says a geometrically broken render looks fine; a loop that improves slowly never ends.

## Provenance

jangtrinh/design-os-3d-blender img2threejs forge/stage4_review/vlm_gate.py, calibrate_eye.py, correction_loop.py

## Links

- alternative to [Let a generation quality judge fail open with one retry](let-a-generation-quality-judge-fail-open-with-one-retry.md) (`method:let-a-generation-quality-judge-fail-open-with-one-retry`): this keeps the model judge subordinate and calibrated, with a hard loop ceiling, instead of fail-open
- part of [design-os-3d-blender](../repo/jangtrinh--design-os-3d-blender.md) (`repo:jangtrinh/design-os-3d-blender`): method:subordinate-a-vlm-judge-to-deterministic-hard-gates provenance names 'jangtrinh design os 3d blender'
- uses [Divine Eye: deterministic render-to-reference ensemble](../verifier/divine-eye-render-to-reference-ensemble.md) (`verifier:divine-eye-render-to-reference-ensemble`): read in jangtrinh/design-os-3d-blender at 0805b60822e5: .claude/skills/img2threejs/forge/stage4_review/calibrate_eye.py names 'divine eye'
