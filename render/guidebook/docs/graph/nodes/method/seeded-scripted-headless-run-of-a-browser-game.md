# Play a browser game headless with fixed time, seed and an input log

Method · `method:seeded-scripted-headless-run-of-a-browser-game`

Inject a driver before game scripts that freezes clock and random seed, steps the game, replays a key/click log or bot, screenshots where it stops and prints run rows; per-step frame hashes show where runs diverge.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: deterministic replay, frame hash trace, headless game check, input log

## When to use

An agent built or changed an HTML game and needs evidence it boots, responds and is reproducible without a person.

## Decide

Measure and report only; whether a row fails is the calling skill’s decision. Never alter the game so a check can run.

## Inputs

Game folder with index.html, an input log (Enter, ArrowRight:1.5, wait:2, click:text=Start) or bot, seed, step limit.

## Method

1. Load the driver ahead of game code; freeze time and seed randomness. 2. Advance by the game’s fixed step with real key and pointer events. 3. Stop at the given step or when the log ends. 4. Screenshot and emit RUN rows (errors, non-finite values, text on screen). 5. Optionally replay with no input to confirm the game reacts to input. 6. With trace on, hash each frame to find divergence.

## Expected artifact

evidence/play.png plus a TSV of run rows.

## Check

Two runs with the same seed and log produce identical frame hashes; error and non-finite counts are zero.

## Failure clue

Hashes diverge early: the game reads wall-clock time or an unseeded random source.

## Provenance

donchitos/claude-code-game-studios .claude/scripts/one-shot-driver.js, one-shot-run.sh, one-shot-check.sh, page-shot.sh

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:seeded-scripted-headless-run-of-a-browser-game provenance names 'donchitos claude code game studios'

## Linked from

- [Build a playable browser game from a one-page brief, then change or grow it](one-shot-browser-game-from-a-brief.md) (`method:one-shot-browser-game-from-a-brief`) uses this
