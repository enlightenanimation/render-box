# Volumetric underwater god rays by marching one swell field

Method · `method:3d-underwater-god-rays`

March a drifting swell field along each view ray at half resolution so shafts converge on the sun, parallax and carry caustic streaks, with surface underside shimmer and the same light dappling fish.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-underwater-god-rays/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: caustics, god rays underwater, underwater light
- 'caustics' also names, in rank order: `style:glass-and-liquid-gloss`

## When to use

Camera under water with light coming down through it.

## Decide

Ray-march under water; keep screen-space rays only as a weak companion.

## Inputs

Underwater scene, sun, swell parameters, fish.

## Method

March view rays through a shared swell field at half resolution in a half-float target; converge shafts on the sun; add caustic streaks; shade surface underside; reuse the light field on fish; turn down any uniform glow already present.

## Expected artifact

An underwater light module and scene.

## Check

Shafts visible against reduced corona; parallax with camera motion; fish dappled consistently with shafts.

## Failure clue

Flat even glow drowning the shafts, shafts not converging on the sun.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-underwater-god-rays/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-underwater-god-rays provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/3d-underwater-god-rays/demo/build.mjs names 'three'
