# Author KiCad schematics headlessly and trust kicad-cli ERC

Method · `method:author-kicad-schematics-headlessly-and-trust-kicad-cli-erc`

Build schematic sheets through tool calls without the GUI, placing symbols on the connection grid and joining nets by label, and settle disagreements by the official CLI's ERC and render.

- Source: https://github.com/mixelpixx/kicad-mcp-server/blob/efb5ad6bfc19a165d156dc3615525d3f474d4acd/docs/SCHEMATIC_TOOLS_REFERENCE.md
- First published 2025-04-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/mixelpixx/KiCAD-MCP-Server)
- Also called: ERC triage, headless schematic, kicad mcp, schematic authoring agent
- 'kicad mcp' also names, in rank order: `repo:mixelpixx/kicad-mcp-server`

## When to use

An agent must produce a multi-sheet KiCad schematic without a person in the GUI.

## Decide

Treat kicad-cli output (ERC, exports, netlist) as ground truth over the stricter editing parser.

## Inputs

Component list with nets; sheet plan; KiCad 9 or 10 installed.

## Method

Create one sheet from a blank template; add and connect parts in one batch by net name, using global labels across sheets; put origins on a 2.54 mm grid and space parts about 12.7 mm; mark unused pins no-connect; run ERC with kicad-cli and triage each error class; render the sheet and look at it before moving on.

## Expected artifact

A schematic set with zero unexplained ERC errors and a rendered image per sheet.

## Check

kicad-cli ERC report clean or each remaining item explained; netlist export succeeds; rendered sheet shows no overlapping labels.

## Failure clue

Editing tool reports load failure on a file KiCad accepts; off-grid pins that never connect; overlapping global labels.

## Provenance

mixelpixx/KiCAD-MCP-Server docs/HEADLESS_AUTHORING.md

## Links

- part of [KiCAD-MCP-Server](../repo/mixelpixx--kicad-mcp-server.md) (`repo:mixelpixx/kicad-mcp-server`): method:author-kicad-schematics-headlessly-and-trust-kicad-cli-erc provenance names 'mixelpixx kicad mcp server'
- requires [KiCad](../tool/kicad.md) (`tool:kicad`): method:author-kicad-schematics-headlessly-and-trust-kicad-cli-erc inputs names 'kicad'
