# Serve an interactive UI view from an MCP tool

Method · `method:serve-an-interactive-ui-view-from-an-mcp-tool`

Register a UI resource alongside an MCP tool so hosts render an interactive view of the tool's result; existing web apps can be wrapped as hybrid views.

- Source: https://github.com/tldraw/tldraw/blob/ae0ca9ff4d5e908db3f8d33508e539414f45b45b/pnpm-lock.yaml
- First published 2021-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/tldraw/tldraw)
- Also called: MCP Apps, MCP UI, tool view
- 'mcp apps' also names, in rank order: `repo:modelcontextprotocol/ext-apps`, `project:claude-mcp-apps`, `repo:alpic-ai/skybridge`
- 'mcp ui' also names, in rank order: `repo:modelcontextprotocol/ext-apps`, `method:serve-an-interactive-view-from-an-mcp-tool-as-a-ui-resource`

## When to use

A tool's output (a canvas, chart, scene) is better used interactively inside the chat host.

## Decide

Pair each tool with a registered view resource; keep the web app runnable standalone too.

## Inputs

MCP server, tool definitions, a single-file web view.

## Method

Scaffold the view; register it as a UI resource; link the tool to it; pass tool results to the view through the host bridge; handle the view lifecycle; port OpenAI Apps SDK globals to the MCP Apps API when migrating.

## Expected artifact

An MCP server whose tool calls render an interactive view in supporting hosts.

## Check

Call the tool in a host and confirm the view loads with the tool's data.

## Failure clue

View depending on host-specific globals; tool and view schemas drifting.

## Provenance

repo:tldraw/tldraw apps/mcp-app/.claude/skills/create-mcp-app/SKILL.md

## Links

- part of [tldraw](../repo/tldraw--tldraw.md) (`repo:tldraw/tldraw`): method:serve-an-interactive-ui-view-from-an-mcp-tool provenance names 'tldraw tldraw'
