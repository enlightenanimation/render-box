# Camera-correct sky with coherent sun and environment light

Method · `method:3d-sky-background`

Build a sky background (panorama, procedural or hybrid) keeping background, reflection environment and direct sun as three explicit parts sharing one sun direction, with a procedural fallback while assets load.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-sky-background/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: PMREM environment, golden hour, procedural sky, skybox
- 'skybox' also names, in rank order: `skill:render-box-environment-and-diorama`

## When to use

An outdoor or architectural 3D scene needs a sky, golden hour or day-night change.

## Decide

Panorama when cloud composition matters, procedural when the sun moves, hybrid otherwise.

## Inputs

Renderer, camera range, colour pipeline, sky assets.

## Method

Pick representation; render background; build PMREM environment for PBR; drive disk, glow and directional light from one sun vector; add horizon haze; show a procedural gradient immediately and blend in the asset.

## Expected artifact

A sky background with matching environment and sun lighting.

## Check

Sun disk, highlights and shadows agree in direction; an asset load failure still leaves a usable sky.

## Failure clue

Photo background that does not light objects, sun disk and shadows disagree.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-sky-background/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-sky-background provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:3d-sky-background summary names 'three'
