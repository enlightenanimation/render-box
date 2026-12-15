# Give a canvas agent a typed shape schema and tool-only actions

Method · `method:give-a-canvas-agent-a-typed-shape-schema-and-tool-only-actions`

System prompt for a whiteboard agent: describe shape types and their fields (position, size, colour, text, arrow endpoints and bindings, invisible intent note), list actions only as tools, and gate sections by capability flags.

- Source: https://github.com/tldraw/tldraw/blob/ae0ca9ff4d5e908db3f8d33508e539414f45b45b/pnpm-lock.yaml
- First published 2021-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/tldraw/tldraw)
- Also called: canvas agent prompt, tldraw agent, whiteboard agent
- 'whiteboard agent' also names, in rank order: `method:interleave-whiteboard-drawing-blocks-with-spoken-explanation`

## When to use

A model must draw or edit diagrams on a 2D canvas through structured actions.

## Decide

Model emits every edit as a tool call over a declared schema; prompt sections switch on what the agent may do.

## Inputs

Shape schema list, action tools, capability flags derived from enabled actions, chat history and canvas context.

## Method

Build intro and rules sections from flags; list each shape type with its fields; distinguish arrows (bound to shape ids) from arrow-shaped shapes; give a per-shape note field for intent; forbid writing actions as text; build messages with prioritized context parts (history, viewport, selection, screenshots).

## Expected artifact

A system prompt and message list that yield valid canvas tool calls.

## Check

Parse every tool call against the schema; render the canvas and check arrows bind to existing shapes.

## Failure clue

Model writes JSON in prose, arrows pointing to missing ids, overlapping shapes from ignored coordinates.

## Provenance

repo:tldraw/tldraw templates/agent/worker/prompt/

## Links

- part of [tldraw](../repo/tldraw--tldraw.md) (`repo:tldraw/tldraw`): method:give-a-canvas-agent-a-typed-shape-schema-and-tool-only-actions provenance names 'tldraw tldraw'
- uses [JSON](../format/json.md) (`format:json`): method:give-a-canvas-agent-a-typed-shape-schema-and-tool-only-actions failure_clue names 'json'
