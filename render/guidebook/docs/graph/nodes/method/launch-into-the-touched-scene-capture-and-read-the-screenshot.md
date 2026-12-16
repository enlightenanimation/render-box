# Close a visible change only after launching into its scene and reading a screenshot

Method · `method:launch-into-the-touched-scene-capture-and-read-the-screenshot`

Before closing a visible change, launch the engine windowed at fixed size straight into the touched scene, render about 60 frames, capture one image, quit, compare with acceptance criteria and keep the screenshot.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/docs/run-and-observe.md
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: parse check is not a run, run and observe, screenshot evidence

## When to use

An agent finished code that changes UI, visuals or feel and is about to mark it done.

## Decide

Compile and unit tests are not enough; require a retained capture. Do not use headless or null-renderer flags for native engines; headless Chrome is fine for web.

## Inputs

Engine run command from the engine table, a scene path or launch argument, acceptance criteria.

## Method

1. Launch windowed at 1280x720 into the scene the story touched. 2. Wait for real frames. 3. Capture via the engine’s native screenshot hook and exit. 4. Read the PNG and check clipping, overlap, missing art against criteria. 5. Save it under the QA evidence folder.

## Expected artifact

A screenshot per closed story in the evidence folder.

## Check

Story cannot close without an evidence file whose content matches the criteria.

## Failure clue

Feature is only reachable through menus: the story lacks a launch argument for its surface.

## Provenance

donchitos/claude-code-game-studios .claude/docs/run-and-observe.md, .claude/engines/engines.tsv

## Links

- alternative to [Check build, runtime and visuals after every game edit](check-build-runtime-and-visuals-after-every-game-edit.md) (`method:check-build-runtime-and-visuals-after-every-game-edit`): per-story close gate across Godot/Unity/Unreal/web with launch-into-scene arguments rather than per-edit browser checks
- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:launch-into-the-touched-scene-capture-and-read-the-screenshot provenance names 'donchitos claude code game studios'
- uses [godot](../tool/godot.md) (`tool:godot`): read in donchitos/claude-code-game-studios at abc0de79d6ce: .claude/docs/run-and-observe.md names 'godot'
