# Build CAD over MCP library-first, then placed primitives

Method · `method:build-cad-over-mcp-library-first-then-placed-primitives`

An agent driving FreeCAD over MCP reads the document state first, inserts a library part when one exists, otherwise builds named primitives and edits their properties, always setting position, scale and rotation explicitly and checking a screenshot.

- Source: https://github.com/neka-nat/freecad-mcp/blob/72ec8af8c2dd44455532c2aed643e93ff9cb7512/src/freecad_mcp/prompt_text.py
- First published 2023-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/neka-nat/freecad-mcp)
- Also called: cad agent asset creation, freecad mcp strategy

## When to use

Creating or editing CAD objects through the FreeCAD MCP server.

## Decide

Library part before primitives; explicit placement for every object.

## Inputs

Open FreeCAD with the RPC addon, a document.

## Method

get_objects to read state; check the parts list and insert if present; else create primitives and edit properties; name objects clearly; set placement; view or screenshot to verify; for analysis, run FEM as in the cantilever example.

## Expected artifact

A FreeCAD document with named, placed objects.

## Check

Object list and screenshot show expected parts at expected positions; native scenario tests cover capture, FEM, property edit and rollback.

## Failure clue

Objects stacked at the origin because placement was left default.

## Provenance

neka-nat/freecad-mcp src/freecad_mcp/prompt_text.py, docs/, examples/cantilever_fem.py, tests/native/

## Links

- part of [freecad-mcp](../repo/neka-nat--freecad-mcp.md) (`repo:neka-nat/freecad-mcp`): method:build-cad-over-mcp-library-first-then-placed-primitives trigger names 'freecad mcp'
- requires [FreeCAD](../tool/freecad.md) (`tool:freecad`): method:build-cad-over-mcp-library-first-then-placed-primitives inputs names 'freecad'
