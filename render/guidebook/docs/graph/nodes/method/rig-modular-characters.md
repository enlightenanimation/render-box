# Build a modular rigged 3D character from a design sheet

Method · `method:rig-modular-characters`

From an owner's character sheet produce a modular character (separate face, hair, fitted armour), a Blender control rig, baked hair and cloth, a three.js viewer and a 4K motion review, with measured checks for wrists, feet and clipping.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/rig-modular-characters/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: character rig, cloth bake, modular character, retarget
- 'character rig' also names, in rank order: `skill:render-box-rigged-character-and-motion-cycle`
- 'retarget' also names, in rank order: `skill:render-box-rigged-character-and-motion-cycle`

## When to use

A full character build, retargeting a movement library, or repairing sliding feet, twisted wrists or cloth clipping.

## Decide

Reproduce a repair in the delivered asset first and keep the previous version as a baseline; start at the affected stage.

## Inputs

Character sheet with a face anchor and neutral A-pose, destination format (blend, GLB), motion library.

## Method

Record height and axes; generate or model parts; separate deform skeleton from visible geometry; rig in Blender; bake hair and cloth; retarget clips and compare side by side with the source rig frame by frame; measure wrist bend and twist relative to bind pose; export GLB and review in a viewer at 4K.

## Expected artifact

Rigged modular GLB/blend plus a motion review page.

## Check

Side-by-side source vs target playback matched by time; wrist, elbow, knee measurements within limits; foot contact stable.

## Failure clue

Twisted wrists on held props, sliding feet, cloth through armour.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/rig-modular-characters/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:rig-modular-characters provenance names 'mengto skills'
- requires [blender](../tool/blender.md) (`tool:blender`): method:rig-modular-characters method names 'blender'
- uses [motion.retarget](../op/motion.retarget.md) (`op:motion.retarget`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/rig-modular-characters/SKILL.md names 'blender', which op:motion.retarget runs (tool:blender)
- uses [three](../tool/three.md) (`tool:three`): method:rig-modular-characters summary names 'three'
