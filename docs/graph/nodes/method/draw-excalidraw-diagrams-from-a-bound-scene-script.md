# Draw Excalidraw diagrams from a bound scene script

Method · `method:draw-excalidraw-diagrams-from-a-bound-scene-script`

Generate .excalidraw JSON from a small Python scene helper (boxes, bound arrows, notes, frames) instead of hand-editing elements, then run a verdict on the file.

- Also called: architecture diagram, excalidraw json, whiteboard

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
- implements [Excalidraw scene](../format/excalidraw.md) (`format:excalidraw`)
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
- requires [Excalidraw](../tool/excalidraw.md) (`tool:excalidraw`)
