# Woven cloth material in three.js without texture stretch

Method · `method:3d-cloth-material`

Hang cloth as rows driven by tangent angle so arc length equals the rest coordinate and the weave never stretches; add thread-level weave normals, sheen, hem thickness, stitches, wear and light through thin fabric.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-cloth-material/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: cloth shader, fabric material, sheen, weave normal map

## When to use

A drape, banner or cloth in a WebGL scene reads as plastic, a stretched texture or a flat plane.

## Decide

Use a static fold curve parameterised by tangent angle for authored drapes; simulate and bake only when the cloth must collide or flow.

## Inputs

Fabric type (linen, silk, wool, canvas), fold layout, key light direction, texel budget.

## Method

Build the drape row by row from a tangent-angle fold signal so texture coordinates follow arc length; bake a periodic weave (plain, twill or satin) to a normal map; add sheen and anisotropic highlight per fibre direction; turn hems under with real thickness; add stitches, seams and frayed edges; darken fold creases; vary dye and wear on thread tops; add a transmission term for thin cloth lit from behind.

## Expected artifact

A three.js cloth mesh plus material that holds up at macro range.

## Check

Score the close-up against a 0-10 rubric (flat plane, convincing at arm's length, photographic macro) and inspect weave scale across folds for stretching.

## Failure clue

Weave cells widening on steep folds, plastic-looking specular, edges with no thickness, cloth glowing evenly regardless of light side.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-cloth-material/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-cloth-material provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:3d-cloth-material expected_artifact names 'three'
