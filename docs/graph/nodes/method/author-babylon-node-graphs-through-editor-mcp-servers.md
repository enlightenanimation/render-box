# Author Babylon.js node graphs through editor MCP servers

Method · `method:author-babylon-node-graphs-through-editor-mcp-servers`

Babylon.js ships MCP servers for its node material, geometry, particle, render-graph, GUI, flow-graph and smart-filter editors, so an agent builds those assets as validated JSON graphs with example files to start from.

- Source: https://github.com/babylonjs/babylon.js/blob/f470116247f55e6e91545d0199da828f9a7a2c39/packages/tools/README.md
- First published 2013-06-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/BabylonJS/Babylon.js)
- Also called: babylon gui mcp, flow graph mcp, nme mcp, node material editor mcp

## When to use

An agent must produce a shader material, procedural geometry, particle system, GUI layout or interaction graph for a Babylon.js scene.

## Decide

Use the editor MCP for that asset kind and start from the nearest shipped example graph.

## Inputs

Target asset kind, scene attachment, example graph JSON.

## Method

Pick the MCP server for the asset; load an example (bricks, grass, skin, fountain, HUD, click-to-jump); add, connect and set nodes through tools that validate input and graph shape; attach to a scene; export the JSON for the runtime loader.

## Expected artifact

Node graph JSON loadable by Babylon.js.

## Check

Server-side JSON and scene-attachment validation pass; the playground renders it.

## Failure clue

Graph valid but unconnected outputs render black; wrong block type for target.

## Provenance

babylonjs/babylon.js packages/tools/*-mcp-server/examples and mcp-server-core

## Links

- part of [Babylon.js](../repo/babylonjs--babylon.js.md) (`repo:babylonjs/babylon.js`): method:author-babylon-node-graphs-through-editor-mcp-servers summary names 'babylon js'
- requires [JSON](../format/json.md) (`format:json`): method:author-babylon-node-graphs-through-editor-mcp-servers inputs names 'json'
- uses [babylonjs](../tool/babylonjs.md) (`tool:babylonjs`): method:author-babylon-node-graphs-through-editor-mcp-servers provenance names 'babylonjs'
