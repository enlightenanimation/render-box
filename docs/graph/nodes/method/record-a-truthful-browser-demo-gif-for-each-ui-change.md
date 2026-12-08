# Record a truthful browser demo GIF for each UI change

Method · `method:record-a-truthful-browser-demo-gif-for-each-ui-change`

Every PR that changes visible GUI behaviour carries a short GIF recorded from the real server and model flow, captured by browser control or recorded video, encoded deterministically and split when over the size limit.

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

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- requires [Playwright](../tool/playwright.md) (`tool:playwright`)
