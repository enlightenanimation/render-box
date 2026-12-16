# Ice and frost skill VFX: grown dendritic frost and traced convex ice

Method · `method:ice-frost-skill-vfx`

Grow frost as a CPU dendritic tree from a seed (stems, barbs and sub-barbs competing in one time-ordered queue) baked to a distance field the shader draws with bright tips; ice spikes as convex plane sets traced exactly with refraction, total internal reflection and Beer-Lambert absorption.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/ice-frost-skill-vfx/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: dendritic growth, frost vfx, ice shader, refraction
- 'refraction' also names, in rank order: `style:glass-and-liquid-gloss`

## When to use

An ice or frost game skill whose frost looks painted or ice looks like plastic.

## Decide

Grow frost procedurally and trace ice analytically rather than texturing.

## Inputs

Project THREE, skill timeline, ground.

## Method

Grow the dendrite on CPU with competition; bake to a distance field; shade growth over time with rime and glints; build spikes as clipped plane sets traced in object space with IOR about 1.31 and limited bounces; share clock and composite with sibling effects.

## Expected artifact

Frost and ice effect modules and demo.

## Check

Contact strips judged with the skill rubrics; growth reads outward from seed.

## Failure clue

Fern-like painted frost, ice without internal reflections, hitches from first shader use.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/ice-frost-skill-vfx/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:ice-frost-skill-vfx provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:ice-frost-skill-vfx inputs names 'three'
