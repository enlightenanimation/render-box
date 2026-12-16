# Hyperreal PBR metal lit by a dark studio of bright cards

Method · `method:3d-metal-material`

Treat metals as true conductors (metalness 1, measured F0 tint) with spatially varied roughness, anisotropic brushing, patina and worn edges, lit by a dark HDR environment of hard bright window cards prefiltered with PMREM.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-metal-material/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: PBR metal, PMREM, brushed metal, metal shader
- 'pmrem' also names, in rank order: `method:fix-a-three-js-pbr-look-by-environment-colour-space-tone-map-exposure`

## When to use

Metal reads as grey plastic, dull blur or a black hole.

## Decide

Fix the environment first (bright hard-edged cards in darkness), then vary roughness across the surface.

## Inputs

Metal type and finish, product geometry, environment map.

## Method

Set metalness 1 and F0 from measured values; build a dark studio environment with few bright cards and prefilter it; vary roughness spatially; add anisotropic streaks for brushed finishes; add patina and edge wear; self-score each axis with evidence.

## Expected artifact

A three.js metal material and studio environment.

## Check

Self-score table per axis with evidence on a macro render; reflections must show edges and structure.

## Failure clue

Grey flat metal (no bright cards), CG-clean surfaces (no roughness variation), black reflections.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-metal-material/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-metal-material provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:3d-metal-material expected_artifact names 'three'
