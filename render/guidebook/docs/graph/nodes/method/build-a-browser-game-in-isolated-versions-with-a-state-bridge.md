# Build a browser game in isolated versions with a state bridge

Method · `method:build-a-browser-game-in-isolated-versions-with-a-state-bridge`

Compile each save into an isolated version so a broken edit never replaces the last working game; the game exposes a bridge (mode, pause, restart, stats, capture/restore state) and signals ready after first render.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/godogen/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: babylon.js game, game state snapshot, progressive game build

## When to use

An agent builds a game while a person watches or plays.

## Decide

Keep the previous version visible until the new one renders; never signal ready before rendering.

## Inputs

Game concept, starter project.

## Method

Report phase in a progress file; edit sources; run the check after each milestone; implement window bridge methods returning real values; dispatch a ready event after first render; capture state under 64 KiB with a schema id.

## Expected artifact

A playable build and state snapshots.

## Check

Viewer check reports render with no errors; restore(capture()) resumes the same state.

## Failure clue

Ready fired before render, stats returning invented numbers.

## Provenance

github.com/autonomous-ai/openharness store/agents/godogen

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:build-a-browser-game-in-isolated-versions-with-a-state-bridge provenance names 'autonomous ai openharness'
- part of [godogen](../repo/htdt--godogen.md) (`repo:htdt/godogen`): method:build-a-browser-game-in-isolated-versions-with-a-state-bridge provenance names 'godogen'
