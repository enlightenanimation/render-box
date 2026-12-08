# Prove Godot mechanics with native assertions before web export

Method · `method:prove-godot-mechanics-with-native-assertions-before-web-export`

Keep gameplay assertions in a native GDScript proof run headless, then do a staged web export and play the real build; export success alone is not verification.

- Also called: gdscript test, godot, web export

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

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
- requires [godot](../tool/godot.md) (`tool:godot`)
- uses [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`)
