# Edit a live Blender scene through MCP in small verified steps

Method · `method:edit-a-live-blender-scene-through-mcp-in-small-verified-steps`

Connect to Blender through its MCP bridge, read the scene before editing, make small serialized changes with Python and read state back after each, and never treat a transport success as a scene change.

- Source: https://github.com/nousresearch/hermes-official-plugins/blob/006253fa6fd766b05461b44b28aa613111be701b/blender/skills/blender/SKILL.md
- First published 2026-10-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/NousResearch/hermes-official-plugins)
- Also called: agent edits blender scene

## When to use

An agent must inspect or change an open Blender scene.

## Decide

Use the live bridge for interactive edits and screenshots; use background CLI tools only for saved files.

## Inputs

A Blender 5.1+ install with the bridge add-on, the scene, the requested change.

## Method

Find one Blender installation and use it throughout. Check the bridge by asking for the scene summary; on connection errors fix the add-on or port rather than retrying edits. Ask before modifying an existing project. Read objects and properties first; run small Python snippets that return a dict of the values they changed; query again after each change; take a window screenshot after each visible change. Confirm paths before saving or exporting and delete only objects you created.

## Expected artifact

The modified scene plus a readback dict and screenshot per step.

## Check

Readback values match the intended change; screenshots show it; untouched objects keep their state.

## Failure clue

A batch of edits reports success while objects are unchanged, or a readiness test overwrote a saved file.

## Provenance

nousresearch/hermes-official-plugins blender/skills/blender/SKILL.md

## Links

- part of [Hermes official plugins](../repo/nousresearch--hermes-official-plugins.md) (`repo:nousresearch/hermes-official-plugins`): method:edit-a-live-blender-scene-through-mcp-in-small-verified-steps provenance names 'nousresearch hermes official plugins'
- requires [blender](../tool/blender.md) (`tool:blender`): method:edit-a-live-blender-scene-through-mcp-in-small-verified-steps inputs names 'blender'
