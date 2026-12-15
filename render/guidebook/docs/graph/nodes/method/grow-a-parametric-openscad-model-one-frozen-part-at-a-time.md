# Grow a parametric OpenSCAD model one frozen part at a time

Method · `method:grow-a-parametric-openscad-model-one-frozen-part-at-a-time`

Plan an ordered list of physical parts from text and a reference image, have a reviewer only add or sharpen parts, then generate OpenSCAD for exactly one part per step against renders of what exists, freezing each part once accepted.

- Source: https://github.com/spatiaos/procedura/blob/2bbbbccb891a4c53a96de24750b7b366eebee574/prompts/plan_system.md
- First published 2026-08-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/SpatiaOS/Procedura)
- Also called: image to OpenSCAD, parametric model agent, part by part CAD
- 'image to openscad' also names, in rank order: `repo:spatiaos/procedura`

## When to use

A detailed object must be modelled as editable code and single-shot generation misses parts or mangles proportions.

## Decide

Decompose into parts first; generate one part per step; earlier parts are never re-emitted.

## Inputs

Text spec, reference image (or a generated isometric product render), optional assembly or motion mode.

## Method

Optionally render a clean isometric reference from the text. Plan ordered top-level parts with sizes and attachments; review the plan, adding missing visible parts and sharpening vague ones only. For each part, show the SCAD so far and its render, ask for one new module that overlaps its neighbour by at least 0.5 mm and keeps faithful size and pose; in assembly mode add real mating features (bolt patterns, pegs, tabs). Compile, check connectivity, freeze. Alternatively let a planner name the single next part until it declares completion.

## Expected artifact

An OpenSCAD program of named part modules and its compiled mesh.

## Check

Compile succeeds; each part connects; renders from several views match the reference part list.

## Failure clue

Floating parts; a later step redefines an earlier part; scale drift between parts.

## Provenance

spatiaos/procedura prompts/plan_system.md, plan_review_system.md, plan_next_system.md, scad_part_system.md, scad_part_assembly_addendum.md

## Links

- alternative to [Write parametric OpenSCAD with customizer ranges](write-parametric-openscad-with-customizer-ranges.md) (`method:write-parametric-openscad-with-customizer-ranges`): grows a model incrementally from a reference image instead of writing one parametric file
- part of [Procedura](../repo/spatiaos--procedura.md) (`repo:spatiaos/procedura`): method:grow-a-parametric-openscad-model-one-frozen-part-at-a-time provenance names 'spatiaos procedura'
- requires [OpenSCAD](../tool/openscad.md) (`tool:openscad`): method:grow-a-parametric-openscad-model-one-frozen-part-at-a-time method names 'scad'
- uses [OpenSCAD](../format/scad.md) (`format:scad`): method:grow-a-parametric-openscad-model-one-frozen-part-at-a-time summary names 'openscad'
