# Point-cloud and wireframe scan driven by one signed distance

Method · `method:build-point-cloud-scan`

Latch the scan origin in the right space (world for a district, body for a character), and drive dots, edges and the solid surface from one signed distance so every pass agrees which side is scanned.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-point-cloud-scan/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: character swap scan, point cloud scan, scan reveal
- 'scan reveal' also names, in rank order: `method:build-wireframe-scan-reveal`

## When to use

City survey pulses, staged reveals or character swaps with travelling dots and wireframe.

## Decide

Choose world or object space for the scanner; use XZ distance for cylindrical street surveys.

## Inputs

Mesh topology, origin, radius over time.

## Method

Build a dot and edge cage from the mesh; latch origin at trigger; compute behind = radius minus distance; use the sign in dot, edge and surface shaders; restrain the band width.

## Expected artifact

A scan effect.

## Check

Pause at start, middle, end; orbit behind: final mesh fully resolved, band wraps the silhouette.

## Failure clue

Passes disagreeing about the scanned side, scan sliding with the camera.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-point-cloud-scan/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-point-cloud-scan provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/build-point-cloud-scan/SKILL.md names 'three'
