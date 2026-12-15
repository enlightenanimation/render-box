# Plan a Gridfinity drawer organizer through MCP tools

Method · `method:plan-a-gridfinity-drawer-organizer-through-mcp-tools`

Fit a drawer with a Gridfinity grid, size and place bins, split the baseplate to the print bed, estimate filament, and export printable 3MF/STL, all through an app's MCP tools and its documented JSON layout and bin-design files.

- Source: https://github.com/andymai/gridfinity-layout-tool/blob/804cda0c5e6a218125f66e640fa76365502598d6/apps/docs/index.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/andymai/gridfinity-layout-tool)
- Also called: 3mf export, baseplate split, bin design json, drawer organizer, gridfinity
- 'gridfinity' also names, in rank order: `repo:andymai/gridfinity-layout-tool`

## When to use

Someone wants 3D-printed drawer organization designed by an agent.

## Decide

Work in grid units; split anything larger than the print bed; write layout and bin designs as schema-valid JSON.

## Inputs

Drawer inner dimensions, print bed size, items to hold.

## Method

1) Convert drawer size to grid cells and leftover margins. 2) Place bins (reuse catalogue designs or custom compartments/cutouts). 3) Split the baseplate to bed size. 4) Estimate filament and time. 5) Export the print list.

## Expected artifact

Layout JSON, bin design JSON and 3MF/STL files.

## Check

Parts fit the bed; exported meshes are watertight; slicer opens the 3MF.

## Failure clue

Slicer rejecting 3MF with colour data; bins colliding with blocked zones.

## Provenance

andymai/gridfinity-layout-tool skills/gridfinity-layout-tool/SKILL.md; apps/docs/

## Links

- part of [gridfinity-layout-tool](../repo/andymai--gridfinity-layout-tool.md) (`repo:andymai/gridfinity-layout-tool`): method:plan-a-gridfinity-drawer-organizer-through-mcp-tools summary names 'gridfinity'
- uses [3MF](../format/3mf.md) (`format:3mf`): method:plan-a-gridfinity-drawer-organizer-through-mcp-tools summary names '3mf'
- uses [STL](../format/stl.md) (`format:stl`): method:plan-a-gridfinity-drawer-organizer-through-mcp-tools summary names 'stl'

## Linked from

- [Printable bin geometry scenario and export checks](../verifier/printable-bin-geometry-scenario-and-export-checks.md) (`verifier:printable-bin-geometry-scenario-and-export-checks`) verifies this
