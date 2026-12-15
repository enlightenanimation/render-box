# Paint a finished model from a material library extracted from the reference

Method · `method:paint-a-finished-model-from-a-material-library-extracted-from-the-reference`

Extract a faithful inventory of colours and PBR materials from the reference image, assign one library material per part, add sub-part materials where a part contains a different material, then critique four renders and fix colours only.

- Source: https://github.com/spatiaos/procedura/blob/2bbbbccb891a4c53a96de24750b7b366eebee574/prompts/paint_assign_system.md
- First published 2026-08-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/SpatiaOS/Procedura)
- Also called: PBR from image, material assignment, reference paint
- 'pbr from image' also names, in rank order: `repo:peter-kocsis/intrinsicimagediffusion`, `repo:zexinhe/neural-lightrig`

## When to use

Geometry is done and the model must look like the reference without changing shape.

## Decide

Perceive first (library), assign second, detail third, refine last; geometry is frozen throughout.

## Inputs

Reference image, part list with boxes, finished geometry.

## Method

Ask a vision model for a material library (id, name, colour, PBR values, where it appears). Assign one material to every part. Add sub-feature materials (hub inside a wheel, bezel around a lens) with their regions. Render four views, compare with the reference, and adjust colours and materials until they align.

## Expected artifact

Per-part and sub-part material assignments and painted renders.

## Check

Side-by-side renders versus reference; every part assigned.

## Failure clue

Invented materials not in the image; whole parts painted one colour where trim differs.

## Provenance

spatiaos/procedura prompts/paint_extract_system.md, paint_assign_system.md, paint_subparts_system.md, paint_refine_system.md

## Links

- part of [Procedura](../repo/spatiaos--procedura.md) (`repo:spatiaos/procedura`): method:paint-a-finished-model-from-a-material-library-extracted-from-the-reference provenance names 'spatiaos procedura'
