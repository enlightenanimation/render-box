# Screenshot and critique after each structural Blender change

Method · `method:screenshot-and-critique-after-each-structural-blender-change`

When an assistant edits a Blender scene over MCP, take one fast viewport screenshot after each structural operation (add, delete, boolean, modifier, material, light, camera, mesh edit) and write a 2-3 sentence critique before continuing; skip it for renames, queries and saves.

- Source: https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/src/blenderwright/prompts/workflows.py
- First published 2026-03-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/HoldMyBeer-gg/blenderwright)
- Also called: auto critique, viewport screenshot check, visual feedback loop

## When to use

A model builds or edits 3D content blind through tool calls.

## Decide

One screenshot per structural operation or per batch at the end of a multi-step sequence; non-visual changes need none.

## Inputs

Blender session over MCP with a viewport screenshot tool.

## Method

After a structural change capture the viewport; check silhouette and geometry errors, proportions against a scale reference, topology (floating vertices, holes, flipped normals), lighting adequacy; state the next fix; respect a user request to skip screenshots.

## Expected artifact

A build log of short critiques and corrections.

## Check

Count structural operations without a following screenshot; compare critique claims to the image.

## Failure clue

Screenshots after every tiny step exhausting tokens; errors discovered only at the end.

## Provenance

https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/src/blenderwright/prompts/workflows.py

## Links

- part of [blenderwright](../repo/holdmybeer-gg--blenderwright.md) (`repo:holdmybeer-gg/blenderwright`): method:screenshot-and-critique-after-each-structural-blender-change provenance names 'holdmybeer gg blenderwright'
- uses [blender](../tool/blender.md) (`tool:blender`): method:screenshot-and-critique-after-each-structural-blender-change summary names 'blender'
