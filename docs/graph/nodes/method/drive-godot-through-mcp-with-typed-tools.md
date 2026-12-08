# Drive a Godot project through MCP tools

Method · `method:drive-godot-through-mcp-with-typed-tools`

An agent builds a Godot 4 game through an editor plugin's MCP tools: pick the narrowest tool, follow its response contract, recover from typed errors and keep tool output small.

- Source: https://github.com/npgamedev/godot-mcp-toolkit
- Licence: MIT
- Also called: agent game engine, editor plugin tools, godot mcp

## When to use

An MCP-connected agent edits scenes, scripts or runs a Godot project.

## Decide

Prefer targeted scene and node tools over raw file writes; read the tool catalogue's conventions first.

## Inputs

Running Godot editor with the plugin, project path.

## Method

Select tools per task from the catalogue; apply edits through undoable actions; check each response's status and error code; re-run the scene to verify; extend with custom tools only through the extension mechanism.

## Expected artifact

Changed scenes and scripts that load cleanly.

## Check

Project runs without script errors after the edits.

## Failure clue

Large unfiltered tool outputs eating the context; edits outside undo.

## Provenance

npgamedev/godot-mcp-toolkit CompanionSkills/godot-mcp-toolkit/SKILL.md, CLAUDE.md

## Links

- part of [godot-mcp-toolkit](../repo/npgamedev--godot-mcp-toolkit.md) (`repo:npgamedev/godot-mcp-toolkit`)
- requires [godot](../tool/godot.md) (`tool:godot`)

## Linked from

- [Design AI-callable engine toolsets with CRUD symmetry and on-demand discovery](design-ai-callable-engine-toolsets-with-crud-symmetry-and-on-demand-discovery.md) (`method:design-ai-callable-engine-toolsets-with-crud-symmetry-and-on-demand-discovery`) alternative to this
- [Edit a live Blender scene through MCP in small verified steps](edit-a-live-blender-scene-through-mcp-in-small-verified-steps.md) (`method:edit-a-live-blender-scene-through-mcp-in-small-verified-steps`) alternative to this
- [Extend an engine MCP through query, mutate and schema modules, not new tools](extend-an-engine-mcp-through-query-mutate-schema-modules-not-new-tools.md) (`method:extend-an-engine-mcp-through-query-mutate-schema-modules-not-new-tools`) alternative to this
