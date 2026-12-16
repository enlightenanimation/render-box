# AAA-looking game character GLB from concept to lit viewer in an hour

Method · `method:game-dev-character-model`

Design an original character, make a photoreal A-pose concept, run image-to-3D, rig, pose in code, light hangar-style in three.js, capture full, three-quarter, back, face and half views headless with an exit-code arm-fit check, and fix eyes and skin up close.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/game-dev-character-model/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: character viewer, game character model, hangar lighting, image to 3d
- 'image to 3d' also names, in rank order: `method:generate-a-textured-mesh-from-one-image-with-trellis2-in-comfyui`, `method:turn-one-image-into-a-glb-with-a-comfyui-hunyuan3d-graph`, `model:microsoft/trellis`, `model:hunyuan-3d-3-6`

## When to use

A realistic textured rigged character for a game or web scene from a description or reference.

## Decide

Realism comes from concept quality, lighting and eyes, not polygon count (310k and 150k looked the same).

## Inputs

Description or reference, image-to-3D service credits.

## Method

Write the brief; generate a photoreal A-pose concept; run image-to-3D; rig; pose in code; light the viewer; capture five views headless; replace painted eyes with modelled eyes in head-bone space; check every image before showing.

## Expected artifact

A rigged GLB and lit viewer with captures.

## Check

Headless capture script exits non-zero on bad arm fit; manual review of each view for eyes, hands, clipping.

## Failure clue

Painted dead eyes, arms intersecting the body in relaxed pose.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/game-dev-character-model/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:game-dev-character-model provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:game-dev-character-model summary names 'three'
