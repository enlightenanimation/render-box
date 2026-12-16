# Append deterministic guard sentences to a no-negative-prompt video model

Method · `method:append-deterministic-guard-sentences-to-a-no-negative-prompt-video-model`

For a guidance-distilled video model with no negative prompt, fix reported failures by appending short plain sentences to the description, only when the prompt does not ask for the opposite, chosen by matched-seed A/B.

- Source: https://github.com/kiteretsu77/codecopsd/blob/9a0e06b8d7b27ca5fa401c444006d5ace9d1fdad/src/codecopsd/configs/cosmos3.yaml
- First published 2026-11-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/Kiteretsu77/CodecOPSD)
- Also called: H3 prompt fixes, negative prompt alternative, prompt guards, sung dialogue fix

## When to use

A distilled video model keeps adding a known unwanted element (sung lines, invented rings, objects named in dialogue).

## Decide

Use an idempotent sentence at the end of the description field, never inside dialogue tags; enable by default only guards that a matched-seed A/B shows do no harm.

## Inputs

User prompt with dialogue tags; generation mode (text-to-video, add sound, lip-sync).

## Method

Replace ellipses inside dialogue with a comma or full stop (the only change to dialogue words). Add a spoken-not-sung sentence when there is dialogue and no singing asked. Add a bare-hands sentence when hands appear and no jewellery is asked. Optionally keep dialogue-mentioned objects off screen. Skip picture guards when the picture is held and voice guards when audio is supplied. Add each at most once.

## Expected artifact

The same prompt with zero to three guard sentences appended.

## Check

Matched-seed A/B per guard: guarded and unguarded takes compared for the target failure and any new artefact.

## Failure clue

A guard introducing a new stray prop (observed for the off-screen-objects guard), guards duplicated on re-run, edits inside dialogue.

## Provenance

mrbizarro/Phosphene h3_prompt_guards.py; docs/H3_ENGINE.md "Prompt guards"

## Links

- part of [CodecOPSD](../repo/kiteretsu77--codecopsd.md) (`repo:kiteretsu77/codecopsd`): graph-locators.json: definition read in kiteretsu77/codecopsd at 9a0e06b8d7b27ca5fa401c444006d5ace9d1fdad, src/codecopsd/configs/cosmos3.yaml
- part of [phosphene](../repo/mrbizarro--phosphene.md) (`repo:mrbizarro/phosphene`): method:append-deterministic-guard-sentences-to-a-no-negative-prompt-video-model provenance names 'mrbizarro phosphene'
