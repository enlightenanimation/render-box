# Compress a V2V prompt into timed camera beats

Method · `method:write-a-timed-action-script-v2v-prompt-when-the-reference-only-guides`

Telegraphic numbered prompt for short-context video models: goal with an explicit beat schedule in seconds, reference roles, invariants, then dense noun-phrase set and prop inventory.

- Source: https://github.com/PrevisWorld/PrevisWorld/blob/af2eab3a96323b21496e72285002ad608291afa0/data/v2v/prompts/previsworld_v2c_L1_032/minimax_h3.txt
- First published 2026-12-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/PrevisWorld/PrevisWorld)
- Also called: camera beat schedule, minimax h3 v2v prompt, seconds-stamped action prompt, shot list prompt, timed beat prompt, timeline prompt
- 'shot list prompt' also names, in rank order: `method:write-a-cut-sheet-shot-contract-with-a-subject-lock`

## When to use

The target video model rewards short dense prompts (MiniMax H3 style) or truncates long ones, yet the shot has a multi-step camera move.

## Decide

Spend words on a second-by-second camera/action schedule and on invariants; drop prose connectors.

## Inputs

Clay clip timeline, camera move segments, invariant list, inventory of set and props.

## Method

1) Goal line with aspect, duration and an 'a-b s: move' list covering the whole interval; crop at the end, no tail. 2) Reference Roles: what the clay governs and what it does not. 3) Invariants: what never moves or changes. 4) Inventory as noun-phrase sentences per area. 5) For crowd or choreography, one timed line per beat with per-person exceptions.

## Expected artifact

A compact prompt (about 2-3 KB) whose beats sum exactly to the clip length.

## Check

Beat ranges tile [0, duration) without gaps; output camera matches each beat window.

## Failure clue

Beats that leave gaps or overlap, causing the model to invent motion or hold; inventory items drifting to the wrong side.

## Provenance

https://github.com/PrevisWorld/PrevisWorld/tree/af2eab3a96323b21496e72285002ad608291afa0/data/v2v/prompts (minimax_h3.txt per shot)

## Links

- alternative to [Write a clay-bound V2V prompt per video model](clay-previs-to-photoreal-video-prompt.md) (`method:clay-previs-to-photoreal-video-prompt`): same authority split in telegraphic form for short-prompt models
- part of [PrevisWorld](../repo/previsworld--previsworld.md) (`repo:previsworld/previsworld`): method:write-a-timed-action-script-v2v-prompt-when-the-reference-only-guides provenance names 'previsworld previsworld'
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): method:write-a-timed-action-script-v2v-prompt-when-the-reference-only-guides trigger names 'minimax h3'
