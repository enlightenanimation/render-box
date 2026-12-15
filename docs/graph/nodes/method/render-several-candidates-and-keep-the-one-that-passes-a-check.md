# Render several candidates and keep the one that passes a check

Method · `method:render-several-candidates-and-keep-the-one-that-passes-a-check`

For a generated page or image, render a few variants and keep the one that scores best on a stated measurable check such as clean lettering.

- Source: https://github.com/7err4/fumika/blob/6e2af6398d110a951ea8a10557ef08809fe77597/src-tauri/resources/plugins/moss-doujin/nodes/ComfyUI-MOSS-Doujin/easy.py
- Status: proposed
- First published 2026-10-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/7err4/fumika)
- Also called: best of N, candidate selection
- 'best of n' also names, in rank order: `paper:arxiv:2408.03314`

## When to use

Generation is cheap but one sample often has a visible defect.

## Decide

Keep N small (about three) and pick by a declared check, not by taste.

## Inputs

Prompt or layout; check function.

## Method

Render N variants; score each with the check (OCR match for speech bubbles, artefact detector); keep the best; log scores.

## Expected artifact

Chosen render plus per-candidate scores.

## Check

Chosen candidate passes the check; logged scores show why.

## Failure clue

All candidates fail the same check: fix the input, not the sampling.

## Provenance

repo:7err4/fumika (renders three, keeps cleanest); saved reference

## Links

- part of [Fumika](../repo/7err4--fumika.md) (`repo:7err4/fumika`): graph-locators.json: definition read in 7err4/fumika at 6e2af6398d110a951ea8a10557ef08809fe77597, src-tauri/resources/plugins/moss-doujin/nodes/ComfyUI-MOSS-Doujin/easy.py
