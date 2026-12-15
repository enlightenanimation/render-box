# Record a truthful browser demo GIF for each UI change

Method · `method:record-a-truthful-browser-demo-gif-for-each-ui-change`

Every PR that changes visible GUI behaviour carries a short GIF recorded from the real server and model flow, captured by browser control or recorded video, encoded deterministically and split when over the size limit.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/skills/record-browser-gif/SKILL.md
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: browser capture, pr demo gif, ui recording

## When to use

A change alters what a user sees in a web UI.

## Decide

Record from the real running server, never a mock; prefer recorded video for frame rate; one GIF per behaviour.

## Inputs

Running app, scripted interaction, encoder settings.

## Method

Script the interaction, capture frames or video, encode with a fixed palette and frame rate, check size, split if over the limit, attach to the PR.

## Expected artifact

An optimised GIF that shows the changed behaviour end to end.

## Check

Watch the GIF: it shows the real flow and the change; size within the limit.

## Failure clue

A GIF made from fixtures or a stale build, or one too large to attach.

## Provenance

https://github.com/deepseek-ai/deepseek-harness .agents/skills/record-browser-gif/SKILL.md

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:record-a-truthful-browser-demo-gif-for-each-ui-change provenance names 'deepseek ai deepseek harness'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in deepseek-ai/deepseek-harness at da0d9842537f: .agents/skills/record-browser-gif/SKILL.md names 'ffmpeg'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in deepseek-ai/deepseek-harness at da0d9842537f: .agents/skills/record-browser-gif/SKILL.md names 'playwright'
