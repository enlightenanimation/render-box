# Prove Godot mechanics with native assertions before web export

Method · `method:prove-godot-mechanics-with-native-assertions-before-web-export`

Keep gameplay assertions in a native GDScript proof run headless, then do a staged web export and play the real build; export success alone is not verification.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/godot-studio/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: gdscript test, godot, web export
- 'godot' also names, in rank order: `tool:godot`, `repo:godotengine/godot`

## When to use

A Godot game mechanic changed.

## Decide

Assert mechanics natively; then exercise movement and goals in the browser build.

## Inputs

project.godot, scenes, scripts.

## Method

Update proof.gd assertions; run export script (imports, proof, export); load build/web and play.

## Expected artifact

build/web/index.html and a proof log.

## Check

proof.gd passes; browser play reaches goal.

## Failure clue

Export passes while mechanic broken.

## Provenance

github.com/autonomous-ai/openharness store/agents/godot-studio

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:prove-godot-mechanics-with-native-assertions-before-web-export provenance names 'autonomous ai openharness'
- requires [godot](../tool/godot.md) (`tool:godot`): method:prove-godot-mechanics-with-native-assertions-before-web-export inputs names 'godot'
- uses [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`): skill:render-box-game-engines-physics summary names 'godot'
