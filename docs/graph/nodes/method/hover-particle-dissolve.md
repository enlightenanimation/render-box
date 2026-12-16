# Hover particle dissolve around the pointer hit

Method · `method:hover-particle-dissolve`

Keep the original mesh for picking, convert the hit into particle home space, push grains away near the brush with eased exposure and let them reassemble, keeping enough silhouette to read origin.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/hover-particle-dissolve/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: brush particles, hover disintegrate, particle dissolve

## When to use

Interactive product or sculpture where hovering brushes material off.

## Decide

Pick against the real mesh, not the particles.

## Inputs

Mesh, sampled surface points, pointer.

## Method

Sample particle homes on the surface in one pivot space; raycast the original mesh; transform the hit; ease brush position and exposure up fast, down slower with exponential smoothing; seed most grains to stay near and some to drift; reassemble on leave.

## Expected artifact

A dissolve interaction.

## Check

Brush across an edge and through a hole: grains leave at the hit, silhouette remains readable, full recovery after leave.

## Failure clue

Dissolve at the wrong location on transformed instances, grains never returning.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/hover-particle-dissolve/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:hover-particle-dissolve provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/hover-particle-dissolve/demo/index.html names 'three'
