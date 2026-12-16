# Assemble a 3D structure piece by piece from wireframe to solid

Method · `method:3d-construction-sequence`

Animate rigid building or equipment parts arriving at their final transforms in support order, with a wire cage leading the solid and shared timing so shadows and diagonals stay correct.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-construction-sequence/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: assembly animation, build sequence, construction animation
- 'assembly animation' also names, in rank order: `skill:render-box-assembly-and-instruction-guide`, `skill:render-box-exploded-view-assembly-film`, `style:isometric-and-miniature/exploded-and-cutaway-view`

## When to use

A replayable build, fabrication or reconstruction sequence for an existing three.js model.

## Decide

Animate whole rigid pieces with one start time and travel vector each, never per-vertex height-driven reveals.

## Inputs

Model split into buildable parts, support relationships, final transforms.

## Method

Give each part a stable identity, final transform, travel vector and start time; order by support with a small deterministic stagger; move the solid and its wire cage together; bake the same timing into batched geometry attributes; let edges appear just ahead of the solid; make playback scrubbable and deterministic.

## Expected artifact

A scrubbable assembly animation of a three.js scene.

## Check

Scrub a long truss from wire-only to final: corners stay aligned, no shadows from absent parts, diagonals stay straight.

## Failure clue

Stretched diagonals or cracks between parts, shadows cast by pieces not yet placed.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-construction-sequence/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-construction-sequence provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:3d-construction-sequence trigger names 'three'
