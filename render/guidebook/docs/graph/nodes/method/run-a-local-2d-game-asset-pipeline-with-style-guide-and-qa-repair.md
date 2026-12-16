# Run a local 2D game-asset generation pipeline with a style guide and QA repair loop

Method · `method:run-a-local-2d-game-asset-pipeline-with-style-guide-and-qa-repair`

Generate and export 2D sprites, kits, animations, tilesets and VFX through a local tool server: confirm service status and capabilities first, set a project style guide with constrained enums, generate by profile, run QA and repair, and export engine-ready packs.

- Source: https://github.com/jayspiffy/gameassetstudio/blob/b7eff3fa3a91004eac452d51a014e2f085ea8393/skills/game-asset-studio/SKILL.md
- First published 2026-11-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/JaySpiffy/GameAssetStudio)
- Also called: 2d art direction, game assets, sprite generation
- 'game assets' also names, in rank order: `skill:render-box-2d-sprite-tileset-and-ui-kit`
- 'sprite generation' also names, in rank order: `method:route-sprite-requests-to-a-generated-master-or-a-deterministic-renderer`, `method:choose-generated-asset-sources-by-type-and-budget`, `method:codex-gpt-image-2-5-flare`

## When to use

Producing a coherent set of 2D game assets for Godot or Unity.

## Decide

Pick profiles per asset type; pair with art-direction rules (no mixed pixel sizes, disciplined colour ramps, contact shadows) and engine polish.

## Inputs

Project brief, style guide, local image/video models.

## Method

Check status; create project; set style guide; generate; review contact sheets; repair failures; export packs.

## Expected artifact

Engine-ready asset pack in one cohesive style.

## Check

QA passes on every asset; screenshots show no mixed pixel scales or floating sprites.

## Failure clue

Mixels and ungrounded sprites read as AI-generated.

## Provenance

https://github.com/jayspiffy/gameassetstudio/blob/b7eff3fa3a91004eac452d51a014e2f085ea8393/skills/game-asset-studio/SKILL.md

## Links

- part of [Game Asset Studio](../repo/jayspiffy--gameassetstudio.md) (`repo:jayspiffy/gameassetstudio`): method:run-a-local-2d-game-asset-pipeline-with-style-guide-and-qa-repair provenance names 'jayspiffy gameassetstudio'
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): read in jayspiffy/gameassetstudio at b7eff3fa3a91: docs/PHASE1_MASTER_PLAN.md names 'comfyui'
- uses [godot](../tool/godot.md) (`tool:godot`): method:run-a-local-2d-game-asset-pipeline-with-style-guide-and-qa-repair trigger names 'godot'
