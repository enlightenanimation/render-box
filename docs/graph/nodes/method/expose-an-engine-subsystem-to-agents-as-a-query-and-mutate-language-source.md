# Expose an engine subsystem to agents as a query-and-mutate language source

Method · `method:expose-an-engine-subsystem-to-agents-as-a-query-and-mutate-language-source`

Instead of one MCP tool per operation, register each engine subsystem (animation, cameras, terrain, tilemaps, splines, timeline) as a typed source with readable views, writable members and methods inside one generic query/mutate tool pair.

- Also called: engine query language, mcp tool design, reflective api for agents, rql, unity mcp

## When to use

An agent must operate a large engine API (Unity editor) without hundreds of hand-written tools.

## Decide

Expose sources, views and methods to a query/mutate language; add a guide per module to the agent skill; keep custom tools only for what the language cannot express.

## Inputs

Engine object model, list of subsystem types and their safe members and factory methods.

## Method

For each subsystem write a module declaring a source (factory and lookup), views over its objects with writable fields, methods (create, add, bake), and literal converters for engine math types. Render a short usage guide into the shared agent skill. Run member-safety tests that read and write every exposed member, and keep the former tool-to-query table in the README.

## Expected artifact

A module per subsystem used through the same two tools.

## Check

Round-trip tests per view; an on-demand sweep over every public type; recorded tool-call chains compared byte for byte.

## Failure clue

A getter with side effects added objects to the scene, writes that dirty assets, results too long for the context.

## Provenance

IvanMurzak/Unity-MCP extensions/*/AGENTS.md, tests/rql-sweep/AGENTS.md

## Links

- part of [Unity-MCP](../repo/ivanmurzak--unity-mcp.md) (`repo:ivanmurzak/unity-mcp`)
- requires [Unity](../tool/unity.md) (`tool:unity`)
