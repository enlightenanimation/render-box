# Design AI-callable engine toolsets with CRUD symmetry and on-demand discovery

Method · `method:design-ai-callable-engine-toolsets-with-crud-symmetry-and-on-demand-discovery`

Expose an engine editor to agents as small toolsets of static functions: simpler than the engine API, complete (every set has a get, every create a delete), and discovered on demand by the agent rather than memorised.

- Source: https://github.com/epicgames/unreal-engine-skills-for-claude-code-plugin/blob/0e27bde2b55c5d3f6948532f4296aaa3654d8f4b/README.md
- First published 2026-06-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/EpicGames/unreal-engine-skills-for-claude-code-plugin)
- Also called: editor automation tools, toolset design, unreal mcp

## When to use

Giving an agent hands inside a live game engine or DCC editor.

## Decide

Design for what a technical artist would understand, not a mirror of engine internals.

## Inputs

Engine domain, existing tool registry.

## Method

Group functions by domain into toolsets. Keep signatures simple and symmetric (get/set, create/delete, list). Register with the tool registry so the MCP server exposes them. In the agent skill, discover relevant tools for the task, act, then read back state to confirm.

## Expected artifact

A registered toolset and agent actions with readback.

## Check

Every setter has a getter; agent readback matches requested change.

## Failure clue

Agents stuck because a created object cannot be found or removed.

## Provenance

epicgames/unreal-engine-skills-for-claude-code-plugin skills/create-toolset, skills/unreal-mcp

## Links

- part of [Unreal Engine skills for Claude Code](../repo/epicgames--unreal-engine-skills-for-claude-code-plugin.md) (`repo:epicgames/unreal-engine-skills-for-claude-code-plugin`): method:design-ai-callable-engine-toolsets-with-crud-symmetry-and-on-demand-discovery provenance names 'epicgames unreal engine skills for claude code plugin'
- uses [Unreal Engine](../tool/unreal-engine.md) (`tool:unreal-engine`): method:design-ai-callable-engine-toolsets-with-crud-symmetry-and-on-demand-discovery provenance names 'unreal engine'
