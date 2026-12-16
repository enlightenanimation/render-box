# Draw Excalidraw diagrams from a bound scene script

Method · `method:draw-excalidraw-diagrams-from-a-bound-scene-script`

Generate .excalidraw JSON from a small Python scene helper (boxes, bound arrows, notes, frames) instead of hand-editing elements, then run a verdict on the file.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/excalidraw/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: architecture diagram, excalidraw json, whiteboard
- 'architecture diagram' also names, in rank order: `op:d2.render`
- 'excalidraw json' also names, in rank order: `tool:excalidraw`
- 'whiteboard' also names, in rank order: `skill:render-box-explainer`, `style:hand-drawn-sketch-and-doodle`, `tool:excalidraw`

## When to use

A request ends in an editable diagram.

## Decide

Use a scene script with arrows bound to shapes so the diagram stays editable.

## Inputs

Nodes, edges, labels, groups.

## Method

One script per diagram: title, boxes with shapes and colours, arrows bound at both ends, notes, frames around members; save; run the verdict.

## Expected artifact

diagram.excalidraw opening in excalidraw.com and editors.

## Check

Verdict passes; every arrow bound at both ends; no overlapping boxes.

## Failure clue

Arrows that detach when a box moves, overlapping text.

## Provenance

github.com/autonomous-ai/openharness store/agents/excalidraw

## Links

- alternative to [mermaid.render](../op/mermaid.render.md) (`op:mermaid.render`): hand-drawn editable output instead of rendered text diagram
- implements [Excalidraw scene](../format/excalidraw.md) (`format:excalidraw`): method:draw-excalidraw-diagrams-from-a-bound-scene-script summary names 'excalidraw'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:draw-excalidraw-diagrams-from-a-bound-scene-script provenance names 'autonomous ai openharness'
- uses [Excalidraw](../tool/excalidraw.md) (`tool:excalidraw`): method:draw-excalidraw-diagrams-from-a-bound-scene-script summary names 'excalidraw json'
