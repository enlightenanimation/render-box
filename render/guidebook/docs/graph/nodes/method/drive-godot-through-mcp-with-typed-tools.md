# Drive a Godot project through MCP tools

Method · `method:drive-godot-through-mcp-with-typed-tools`

An agent builds a Godot 4 game through an editor plugin's MCP tools: pick the narrowest tool, follow its response contract, recover from typed errors and keep tool output small.

- Source: https://github.com/npgamedev/godot-mcp-toolkit/blob/3ae2d2d0c7ffca159bd1e67ffcb3e5d195018672/README.md
- Licence: MIT
- First published 2026-04-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/NPGameDev/godot-mcp-toolkit)
- Also called: agent game engine, editor plugin tools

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

- part of [godot-mcp-toolkit](../repo/npgamedev--godot-mcp-toolkit.md) (`repo:npgamedev/godot-mcp-toolkit`): method:drive-godot-through-mcp-with-typed-tools provenance names 'npgamedev godot mcp toolkit'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- requires [godot](../tool/godot.md) (`tool:godot`): method:drive-godot-through-mcp-with-typed-tools inputs names 'godot'
