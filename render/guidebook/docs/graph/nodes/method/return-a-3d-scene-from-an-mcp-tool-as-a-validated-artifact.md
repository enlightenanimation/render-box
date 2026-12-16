# Return a 3D scene from an MCP tool as a validated structured artifact

Method · `method:return-a-3d-scene-from-an-mcp-tool-as-a-validated-artifact`

An MCP tool returns an interactive 3D scene as structured content with three required fields (version, kind, https GLB URL) plus optional camera, environment, animation and AR blocks, validated and linted for data minimisation before sending.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/spatial-mcp/plugins/spatial-mcp/skills/spatial-mcp-artifacts/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: mcp 3d result, spatial mcp, structuredContent

## When to use

A tool result should be a viewable 3D model or avatar, or an artifact needs a conformance check.

## Decide

Unknown fields are warnings, not errors; AR support requires at least one AR asset URL.

## Inputs

A public https GLB URL and display options.

## Method

Build the artifact; validate; fix each error by path; lint metadata; emit as structured content with a text fallback.

## Expected artifact

A conformant scene artifact.

## Check

Validator returns valid with no errors.

## Failure clue

http URLs and AR flags without assets are the common rejections.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/spatial-mcp/plugins/spatial-mcp/skills/spatial-mcp-artifacts/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:return-a-3d-scene-from-an-mcp-tool-as-a-validated-artifact provenance names 'nirholas three ws'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:return-a-3d-scene-from-an-mcp-tool-as-a-validated-artifact summary names 'glb'
