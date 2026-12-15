# Gate a browser game behind click-to-play with procedural art

Method · `method:gate-a-browser-game-behind-click-to-play-with-procedural-art`

Build a Phaser game in a live dev-server pane: first scene waits for a click so the webview gets keyboard focus, art is drawn procedurally with no asset files, touch buttons mirror keys, and a build verdict is written.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/phaser/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: click to play, phaser harness, procedural game art, vite game

## When to use

A small game must run in an embedded webview and be checkable.

## Decide

Always gate input behind a click; draw shapes in code rather than load files.

## Inputs

Game idea, 960x540 FIT config.

## Method

One scene per file; boot scene shows click-to-play; generate textures with Graphics; add on-screen touch pad; run the verdict which builds out/dist and checks errors.

## Expected artifact

A playable build and .harness/verdict.json.

## Check

Verdict build passes; keys respond after the first click.

## Failure clue

Keys dead because the webview never got focus, missing asset 404s.

## Provenance

github.com/autonomous-ai/openharness store/agents/phaser

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:gate-a-browser-game-behind-click-to-play-with-procedural-art provenance names 'autonomous ai openharness'
- uses [phaser](../tool/phaser.md) (`tool:phaser`): method:gate-a-browser-game-behind-click-to-play-with-procedural-art summary names 'phaser'
