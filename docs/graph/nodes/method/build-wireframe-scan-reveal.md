# Reveal geometry with a world-space wireframe scan wavefront

Method · `method:build-wireframe-scan-reveal`

One expanding world-space wavefront draws topology at the front as an additive wire cage, holds the solid behind it, then burns the cage away.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/build-wireframe-scan-reveal/SKILL.md
- Also called: scan reveal, wireframe reveal

## When to use

A 3D model entrance should explain its form, not just fade in.

## Decide

Measure every fragment against one shared radius; keep depth testing on unless the cage must show through.

## Inputs

Mesh, its wireframe, scan origin and speed.

## Method

Compute distance to origin per fragment; show cage in a band ahead of the front; reveal solid behind; fade cage; additive blending with depthWrite off and a pale accent.

## Expected artifact

A scan-reveal animation.

## Check

Cage and solid stay in sync with the same radius on every frame.

## Failure clue

Cage visible through the object from disabled depth test.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/build-wireframe-scan-reveal/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [three](../tool/three.md) (`tool:three`)
