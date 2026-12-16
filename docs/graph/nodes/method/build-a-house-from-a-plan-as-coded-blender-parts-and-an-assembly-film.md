# Build a house from a plan as coded Blender parts and an assembly film

Method · `method:build-a-house-from-a-plan-as-coded-blender-parts-and-an-assembly-film`

Turn a floor plan, sketch or reference images into one Blender scene written as a script where every structural part is its own object, match stills against references, then film the house assembling part by part over the input.

- Source: https://github.com/nyxera0x/blueprint/blob/2d3463e42de902bef64157fdfb0dc1d09790b740/SKILL.md
- First published 2026-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/Nyxera0x/blueprint)
- Also called: architecture visualisation, blueprint, build video, house from sketch
- 'blueprint' also names, in rank order: `repo:nyxera0x/blueprint`

## When to use

A plan or sketch of a house should become renders and a walk-through or build film.

## Decide

Model nothing by hand; all geometry is code the agent renders, inspects and fixes.

## Inputs

Plan image or sketch, reference photos, CC0 materials.

## Method

Read the plan; write the scene script with parts per system (footings, posts, boards, roof panels); render stills and compare with references; animate assembly in order with a part counter over the input image; transition to final materials; walk inside; mix sound.

## Expected artifact

Stills and an assembly film.

## Check

Stills match references; part count and order consistent.

## Failure clue

Merged meshes that cannot animate per part; stills drifting from references.

## Provenance

nyxera0x/blueprint SKILL.md

## Links

- part of [blueprint](../repo/nyxera0x--blueprint.md) (`repo:nyxera0x/blueprint`): method:build-a-house-from-a-plan-as-coded-blender-parts-and-an-assembly-film provenance names 'nyxera0x blueprint'
- uses [blender](../tool/blender.md) (`tool:blender`): method:build-a-house-from-a-plan-as-coded-blender-parts-and-an-assembly-film summary names 'blender'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in nyxera0x/blueprint at 2d3463e42de9: README.md names 'ffmpeg'
