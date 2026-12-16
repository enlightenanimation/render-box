# Macro-ready paper sheet material in three.js

Method · `method:3d-paper-material`

Make paper from a baked fibre height and formation field cut by a torn alpha outline with pulled fibres, offset layers for thickness, rolled corner and crease, wicking ink, aged edges and back-light by local formation thinness.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-paper-material/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: deckle edge, paper material, paper shader, washi

## When to use

A hung sheet, scroll, label or shoji pane must survive a macro close-up.

## Decide

Use baked maps once on the GPU and patch MeshPhysicalMaterial rather than a tileable noise texture.

## Inputs

Paper stock (washi, rag, kraft), sheet size, light setup.

## Method

Bake fibre height, formation, fibre and fleck channels into a half-float target; build an alpha mask with torn deckle and frayed fibres; stack offset layers for thickness; add a curl and crease; make ink spread along fibres; tone edges; transmit back light by formation; self-score on an anchored rubric.

## Expected artifact

A paper material and sheet mesh.

## Check

Self-score 0-10 against anchors (flat plane, tileable noise, directional fibre with real edge, passes a macro test).

## Failure clue

Ruler-straight edges, uniform white plane, no thickness at the edge.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-paper-material/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-paper-material provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/3d-paper-material/PROMPT.md names 'three'
