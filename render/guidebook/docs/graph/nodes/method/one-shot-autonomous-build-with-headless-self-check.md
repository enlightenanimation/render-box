# One-shot autonomous build with headless self-check

Method · `method:one-shot-autonomous-build-with-headless-self-check`

Give a builder agent one request and no follow-up; it decides alone, checks its own page by screenshot, records the WebGL renderer, and checks audio numerically because it cannot hear.

- Source: https://github.com/wquguru/fable52-fps-repro/blob/a7e1df3ce32eb2bb05e23ae457fe5fe2bffab961/prompts/builder_system.md
- First published 2026-11-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/wquguru/fable52-fps-repro)
- Also called: autonomous builder prompt, no-question agent run

## When to use

Benchmarking or running an agent on a single-file web build (game, material page, sound board) without a human in the loop.

## Decide

Forbid questions and external assets; require self-verification and a short report with known issues.

## Inputs

One task prompt; output path; a browser automation tool.

## Method

1. System prompt: no further answers, write only to the target folder. 2. Agent opens its page, reads the WebGL renderer string first and reports software rendering (SwiftShader). 3. For sound, render through OfflineAudioContext and check peaks, clipping and silent stretches; state it was not listened to. 4. Report in 3-6 lines.

## Expected artifact

Single HTML file plus a short report naming renderer, file and known issues.

## Check

Screenshot in a real browser; renderer string; offline audio peak/clip/silence numbers.

## Failure clue

Screenshots taken on a software renderer judged as final look; audio passes numerically but sounds wrong.

## Provenance

wquguru/fable52-fps-repro prompts/builder_system.md

## Links

- part of [fable52-fps-repro](../repo/wquguru--fable52-fps-repro.md) (`repo:wquguru/fable52-fps-repro`): method:one-shot-autonomous-build-with-headless-self-check provenance names 'wquguru fable52 fps repro'
