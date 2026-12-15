# Procedural fern and moss forest-floor specimen

Method · `method:forest-floor-specimen`

Model a soil core with sunk stones and moss cushions, grow fern rachis with paired folded pinnae and tapering leaflets placed from sampled terrain height, instanced, with height-weighted wind.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/forest-floor-specimen/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: botanical specimen, fern model, procedural plant

## When to use

A small animated botanical study in a light editorial page.

## Decide

Build plants from rachis, pinnae and leaflets with instancing rather than image cards.

## Inputs

Terrain height function, frond counts, palette.

## Method

Make an irregular closed soil core; sink stones; place moss; root each stem from terrain height; grow a rising rachis with paired pinnae as folded ribbons with a midrib; taper to the tip; instance leaflets; drive wind by base-to-tip weight.

## Expected artifact

An animated 3D specimen.

## Check

Inspect from side and below; silhouette at phone scale; still pose under reduced motion; renderer sleeps when off-screen.

## Failure clue

Floating stems, uniform fronds, whole plant swaying rigidly.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/forest-floor-specimen/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:forest-floor-specimen provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/forest-floor-specimen/demo/index.html names 'three'
