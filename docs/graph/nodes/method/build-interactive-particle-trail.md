# Emit a pointer particle trail by distance travelled

Method · `method:build-interactive-particle-trail`

Emit discrete motes per unit of pointer travel spread along the whole segment into a fixed recycled GPU point pool, with optional keyboard bursts.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/build-interactive-particle-trail/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: particle trail

## When to use

Interactive particle trails, pollen or dust disturbed by a pointer.

## Decide

Emit by distance not by event; fixed pool; use ambient-section-particles for autonomous motes.

## Inputs

Pointer events, GPU points, parameter table.

## Method

Accumulate distance; place motes evenly along each segment; write into a ring buffer; upload only changed range; keep sprites small; reduce lifetime before count on weak devices.

## Expected artifact

A trail with even spacing at any speed.

## Check

Fast and slow strokes give the same spacing; pool size stays fixed.

## Failure clue

Gaps on fast moves; overdraw cost from large sprites.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/build-interactive-particle-trail/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-interactive-particle-trail provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/web-design/build-interactive-particle-trail/demo/index.html names 'three'
