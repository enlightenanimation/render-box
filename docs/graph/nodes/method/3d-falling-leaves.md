# Tumbling 3D falling leaves with shared wind and recycling

Method · `method:3d-falling-leaves`

Instanced two-sided leaves that tumble through face, edge and back, drift sideways coupled to tumble, share a wind field and recycle out of camera view.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-falling-leaves/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: falling leaves 3d, instanced foliage, leaf particles

## When to use

World-space autumn leaves or drifting foliage in a 3D scene.

## Decide

Use real geometry (two-sided quads) not camera-facing sprites, because the edge-on moment sells the effect.

## Inputs

Leaf silhouettes atlas, scene wind, camera, occluders.

## Method

Model one leaf with silhouette and pale back; build a padded atlas; instance many with independent tumble axes; couple sideways drift to tumble phase; apply a shared wind; respect scene occlusion; recycle leaves outside the view frustum; match cutouts in shadow passes or disable leaf shadows.

## Expected artifact

An instanced leaf system in three.js.

## Check

Watch one leaf complete a tumble: face and back differ, edge thins, reset is hidden from every camera direction.

## Failure clue

Leaves popping into view, sprites that never go edge-on, uniform motion across all leaves.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-falling-leaves/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-falling-leaves provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:3d-falling-leaves expected_artifact names 'three'
