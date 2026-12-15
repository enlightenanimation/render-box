# Fill a wall with cabinet modules and derive the cut list

Method · `method:fill-a-wall-with-cabinet-modules-and-derive-the-cut-list`

Measure free stretches along a wall between corners, openings and appliances, split each into even cabinet modules, embed sinks and cooktops with exact cutouts, and emit a cut list per board material.

- Source: https://github.com/leandrodaf/3d-new-era-ai/blob/60f4531587d1b3f34b767915d3d4489cf4452103/crates/newera-mcp/src/prompts/kitchens-and-joinery.md
- First published 2026-09-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/3dneweraai/3d-new-era-ai)
- Also called: cabinet run, joinery cut list, kitchen layout

## When to use

Designing kitchens, wardrobes or built-ins that a joiner will build.

## Decide

Even modules per free stretch; lift-up flaps on wall rows; blind corners keep hinged doors; workshop rules return as notes, not refusals.

## Inputs

Wall geometry with openings and appliances; board specs.

## Method

Dry-run the run to preview modules; place sink and cooktop cabinets; embed appliances; set carcass and front boards; generate cut list rows and sheet counts.

## Expected artifact

Cabinet layout plus a cut list by board.

## Check

Modules fill each stretch exactly; cut list totals match parts.

## Failure clue

Modules overlap a window or door; cutouts misplaced after a move.

## Provenance

leandrodaf/3d-new-era-ai crates/newera-mcp/src/prompts/kitchens-and-joinery.md

## Links

- part of [3d-new-era-ai](../repo/leandrodaf--3d-new-era-ai.md) (`repo:leandrodaf/3d-new-era-ai`): method:fill-a-wall-with-cabinet-modules-and-derive-the-cut-list provenance names 'leandrodaf 3d new era ai'
