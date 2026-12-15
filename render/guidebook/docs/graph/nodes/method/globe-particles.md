# Render a particle globe with core and orbital ring

Method · `method:globe-particles`

A WebGL/three.js particle visualisation with a dense luminous spherical core and a thinner orbital ring or disc, scoped to the globe only.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/globe-particles/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: particle globe

## When to use

A planetary or data-globe hero effect.

## Decide

Silhouette must read as a globe, not a starfield; do not touch page layout.

## Inputs

Three.js, particle counts, colours.

## Method

Sample sphere points with density falloff; add ring/disc particles; additive blending; slow rotation; quick checks.

## Expected artifact

A particle globe.

## Check

Quick checks: globe silhouette readable, ring distinct, performance OK.

## Failure clue

Loose starfield look.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/globe-particles/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:globe-particles provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:globe-particles inputs names 'three'
