# Script product demo captures that drive the real app by labels

Method · `method:script-product-demo-captures-that-drive-the-real-app-by-labels`

Each demo is a script that builds its model through engine commands, drives the real app in a headless browser by names and labels, and turns frames into GIF and MP4, so demos are re-run rather than re-recorded when the UI changes.

- Source: https://github.com/jasonsutter87/sketchcraft/blob/e1e87d7ced38c921a596134d28ade84b84e9a901/.claude/skills/capture-demos/SKILL.md
- First published 2026-11-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/jasonsutter87/sketchcraft)
- Also called: demo gif, feature demo capture, screencast automation
- 'demo gif' also names, in rank order: `method:record-a-ui-demo-gif-from-one-isolated-real-run`

## When to use

Feature demos or learn-center animations must stay current with a changing UI.

## Decide

Address controls by accessible names, never screen positions; set up state by commands, not clicks.

## Inputs

Built app and bridge, demo script with name, title, topic and setup.

## Method

Start the app's command bridge and dev page if absent. For each demo, build the model via commands, then drive the UI by labels with timed steps while capturing frames. Encode GIF for the app and MP4 for posts; write an index JSON. Stop what was started.

## Expected artifact

GIF and MP4 per demo plus a demos index.

## Check

All demos run end to end; frames show the intended feature.

## Failure clue

A renamed button breaks a step; a demo that relied on coordinates drifts.

## Provenance

jasonsutter87/sketchcraft .claude/skills/capture-demos/SKILL.md, tools/demos

## Links

- part of [sketchcraft](../repo/jasonsutter87--sketchcraft.md) (`repo:jasonsutter87/sketchcraft`): method:script-product-demo-captures-that-drive-the-real-app-by-labels provenance names 'jasonsutter87 sketchcraft'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in jasonsutter87/sketchcraft at e1e87d7ced38: tools/demos/lib.mjs names 'ffmpeg'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in jasonsutter87/sketchcraft at e1e87d7ced38: tools/demos/lib.mjs names 'playwright'
