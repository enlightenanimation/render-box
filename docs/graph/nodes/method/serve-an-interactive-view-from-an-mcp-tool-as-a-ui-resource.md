# Serve an interactive view from an MCP tool as a UI resource

Method · `method:serve-an-interactive-view-from-an-mcp-tool-as-a-ui-resource`

Register an HTML UI resource and link it from a tool, so the chat host renders the view in a sandboxed iframe that receives the tool result and can call server tools back through a postMessage bridge.

- Source: https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/AGENTS.md
- First published 2025-11-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/modelcontextprotocol/ext-apps)
- Also called: MCP App, MCP UI, interactive tool output, tool with UI
- 'interactive tool output' also names, in rank order: `repo:modelcontextprotocol/ext-apps`
- 'mcp app' also names, in rank order: `method:build-an-mcp-app-spec-first-and-verify-by-rendering-the-view`
- 'mcp ui' also names, in rank order: `repo:modelcontextprotocol/ext-apps`, `method:serve-an-interactive-ui-view-from-an-mcp-tool`

## When to use

A tool's output (3D scene, chart, map, document, player) is better used than read, inside a chat client.

## Decide

Bundle the view as a single HTML resource; keep data flowing as tool results and tool calls, not through network access the host sandbox may block.

## Inputs

An MCP server with tools, a front-end framework or vanilla JS, the host's CSP rules.

## Method

Build the view into one HTML file, register it as a UI resource, attach its URI to the tool's metadata, and in the view create the App with the postMessage transport, listen for the tool result, render, and call other tools for interaction. Declare needed CSP domains. Test in a basic host and with screenshot end-to-end tests; for existing web apps keep them working standalone and detect the host.

## Expected artifact

A server whose tool calls render an interactive view in supporting hosts.

## Check

Example host shows the view; e2e screenshot tests pass; graceful text fallback in hosts without UI.

## Failure clue

View loads but stays blank because the tool-result listener was attached too late; external assets blocked by CSP.

## Provenance

modelcontextprotocol/ext-apps plugins/mcp-apps/skills/create-mcp-app/SKILL.md and add-app-to-server/SKILL.md

## Links

- cites [Claude interactive connectors (MCP Apps)](../project/claude-mcp-apps.md) (`project:claude-mcp-apps`): method:serve-an-interactive-view-from-an-mcp-tool-as-a-ui-resource provenance names 'mcp apps'
- part of [MCP Apps SDK (ext-apps)](../repo/modelcontextprotocol--ext-apps.md) (`repo:modelcontextprotocol/ext-apps`): method:serve-an-interactive-view-from-an-mcp-tool-as-a-ui-resource provenance names 'modelcontextprotocol ext apps'
- uses [HTML](../format/html.md) (`format:html`): method:serve-an-interactive-view-from-an-mcp-tool-as-a-ui-resource summary names 'html'
