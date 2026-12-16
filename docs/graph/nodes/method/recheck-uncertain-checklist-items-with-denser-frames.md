# Recheck uncertain checklist items with denser frames

Method · `method:recheck-uncertain-checklist-items-with-denser-frames`

Run a cheap windowed VLM pass over all checkpoints, then re-judge only the unverifiable or conflicting ones with larger, denser frame pairs and stated rules on visibility, occlusion and exceptions.

- Source: https://github.com/previsworld/previsworld/blob/af2eab3a96323b21496e72285002ad608291afa0/clay/docs/evaluation.md
- First published 2026-12-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/PrevisWorld/PrevisWorld)
- Also called: VLM recheck pass, checklist judge recheck

## When to use

A VLM checklist judge over a long render leaves items unverifiable or contradicts itself across windows.

## Decide

Spend extra frames only on undecided items; keep 'unverifiable' for real ambiguity or missing evidence, never for 'cannot rule out hidden content'.

## Inputs

Frozen checklist with time scopes; reference/render frame pairs; earlier pass observations.

## Method

1. First pass: 4 fps small frames in 8 s windows, outcome per item per window (matched/violated/unverifiable/not_in_window). 2. Merge windows; conflicts become unresolved. 3. Recheck those with bigger, denser pairs over the inspected spans, passing the earlier note. 4. Apply rules: required content must be recognizably shown over the span; brief occlusion decides nothing; clearance may be inferred from motion; composite items need every sub-condition; exceptions must quote the query. 5. Return JSON with an explicit basis per item.

## Expected artifact

Per-item outcome with basis and time ranges; scalar only when nothing is pending.

## Check

Count pending items after recheck; a score with pending items is marked invalid rather than exported.

## Failure clue

Judge keeps items unverifiable to avoid committing; overview tiles used as verdict evidence; a later state taken as proof of an earlier hidden action.

## Provenance

PrevisWorld clay/docs/prompts (WINDOW_PROMPT, JUDGE4, RECHECK) and clay/docs/evaluation.md at pin af2eab3

## Links

- part of [PrevisWorld](../repo/previsworld--previsworld.md) (`repo:previsworld/previsworld`): method:recheck-uncertain-checklist-items-with-denser-frames provenance names 'previsworld'
