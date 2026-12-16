# Record a UI demo GIF from one isolated real run

Method · `method:record-a-ui-demo-gif-from-one-isolated-real-run`

Record a short demo of a UI change from the PR branch's real service and model in one isolated run, encode it with trimming and an end hold, and recheck the PR head before attaching.

- Source: https://github.com/fei2411/deepseek-bot/blob/75ad7f7bd45573c1ed2c9b58dcd41f790c9eb104/.agents/skills/record-browser-gif/SKILL.md
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/Fei-Craft/DS-Bot)
- Also called: PR evidence recording, demo GIF
- 'demo gif' also names, in rank order: `method:script-product-demo-captures-that-drive-the-real-app-by-labels`

## When to use

A PR changes visible UI behaviour and needs evidence.

## Decide

Use real service and model, not mocks; one storyboard from one run.

## Inputs

PR branch, browser automation, encoder script.

## Method

Start service from branch; record the flow; trim, speed, hold end frame, cap size; verify artefact and head commit; attach.

## Expected artifact

Small GIF showing the real behaviour.

## Check

GIF matches current head; frames show the claimed change.

## Failure clue

GIF from an older commit; stitched from several runs.

## Provenance

fei2411/deepseek-bot .agents/skills/record-browser-gif/SKILL.md

## Links

- part of [DeepSeek-Bot](../repo/fei2411--deepseek-bot.md) (`repo:fei2411/deepseek-bot`): method:record-a-ui-demo-gif-from-one-isolated-real-run provenance names 'fei2411 deepseek bot'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in fei2411/deepseek-bot at 75ad7f7bd455: .agents/skills/record-browser-gif/SKILL.md names 'playwright'
