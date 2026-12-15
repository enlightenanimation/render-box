# Relight a flat painting with depth, normal and roughness maps

Method · `method:relight-painted-surfaces`

Steer one directional light across a painted layer using derived depth, normal and roughness maps, compositing the signed colour difference over the original so highlights move while the painted silhouette stays registered.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/relight-painted-surfaces/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: 2.5D relight, holographic card, normal map painting

## When to use

Pointer-driven highlights on illustrated metal, skin, cloth or paper in a 2D painting or card.

## Decide

Relight the flat layer via signed difference; use real 3D materials for modelled objects.

## Inputs

Painting, depth map (or a monocular depth model via ONNX), normal and roughness maps.

## Method

Estimate or paint depth; derive normals; paint roughness per material; compute light response for the pointer direction; composite only the signed difference over the baked painting; keep maps registered to the silhouette.

## Expected artifact

A relit painting shader.

## Check

Pointer over empty space turns reflections on distant details; silhouette never shifts; inspect each map for registration.

## Failure clue

Painting washes out (absolute lighting instead of difference), misregistered highlights.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/relight-painted-surfaces/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:relight-painted-surfaces provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/relight-painted-surfaces/demo/index.html names 'three'
