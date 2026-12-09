# Extend an engine MCP through query, mutate and schema modules, not new tools

Method · `method:extend-an-engine-mcp-through-query-mutate-schema-modules-not-new-tools`

Keep an engine MCP's tool surface fixed at three generic tools (query, mutate, schema) and add each engine feature as a module of typed adapters, methods, validation rules and an agent guide rendered into the core skill, instead of adding one MCP tool per feature.

- Source: https://github.com/IvanMurzak/Godot-MCP/blob/81e695940260052bea37363fc920237e0b3f4de1/AGENTS.md
- Also called: godot mcp extension, mcp tool sprawl, query mutate schema, rql

## When to use

An agent-facing editor bridge needs to cover more engine features (animation, navigation, particles, tilemaps) without growing its tool list.

## Decide

New editor data access goes into a query module; no new MCP tool.

## Inputs

Engine editor plugin, a shared MCP server, the feature's engine API.

## Method

Write one adapter per engine type exposing readable rows and mutation methods; keep validation rules and the guide in pure code outside editor-only guards; register the module in an explicit inventory; render the guide into the core skill; ship each module as its own package with pinned test addons.

## Expected artifact

A feature module the existing query/mutate/schema tools can use immediately.

## Check

Every guide example replays live against an editor (see the guide-example verifier).

## Failure clue

Tool lists that grow per feature and overflow the agent's context.

## Provenance

https://github.com/IvanMurzak/Godot-MCP/blob/81e695940260052bea37363fc920237e0b3f4de1/AGENTS.md; https://github.com/IvanMurzak/Godot-MCP/blob/81e695940260052bea37363fc920237e0b3f4de1/extensions/AGENTS.md

## Links

- alternative to [Drive a Godot project through MCP tools](drive-godot-through-mcp-with-typed-tools.md) (`method:drive-godot-through-mcp-with-typed-tools`): one generic query layer with feature modules instead of many narrow tools
- part of [Godot-MCP](../repo/ivanmurzak--godot-mcp.md) (`repo:ivanmurzak/godot-mcp`)
- requires [godot](../tool/godot.md) (`tool:godot`)

## Linked from

- [Replay every guide example live against the editor](../verifier/replay-every-guide-example-live-against-the-editor.md) (`verifier:replay-every-guide-example-live-against-the-editor`) verifies this
