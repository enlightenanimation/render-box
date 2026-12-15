# Route a diagram request to clean SVG or editable Excalidraw

Method · `method:route-a-diagram-request-to-clean-svg-or-editable-excalidraw`

Choose the diagram output by use (editable whiteboard vs standalone page vs architecture), extract nodes and edges, pick the layout first, then emit one self-contained file and parse it.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/skills/diagram-maker/SKILL.md
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: diagram, excalidraw, svg diagram
- 'diagram' also names, in rank order: `skill:render-box-infographic-and-diagram`
- 'excalidraw' also names, in rank order: `tool:excalidraw`

## When to use

Someone asks for a concept, flow or architecture diagram.

## Decide

Editable or collaborative: Excalidraw JSON; polished standalone: inline SVG in one HTML; infrastructure topology: architecture SVG.

## Inputs

Nodes, groups, labels, directed relations.

## Method

Extract entities and relations; choose layout (left-right, top-down, hub, swimlane, layers); keep 5-9 main elements with short labels; draw connectors before boxes so arrows sit behind; use semantic colours; no external fonts or assets; write the file and parse it to verify.

## Expected artifact

diagram.html with inline SVG or diagram.excalidraw.

## Check

File parses; text never touches box borders; every directed edge has a marker.

## Failure clue

Rainbow colours, overcrowded nodes, arrows drawn over boxes.

## Provenance

repo:openclaw/openclaw skills/diagram-maker/SKILL.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:route-a-diagram-request-to-clean-svg-or-editable-excalidraw provenance names 'openclaw openclaw'
- uses [SVG](../format/svg.md) (`format:svg`): method:route-a-diagram-request-to-clean-svg-or-editable-excalidraw decision names 'svg'
- uses [Excalidraw](../tool/excalidraw.md) (`tool:excalidraw`): method:route-a-diagram-request-to-clean-svg-or-editable-excalidraw summary names 'whiteboard'

## Linked from

- [Route a visual explanation by intent to SVG, chart, Mermaid, HTML or Manim](route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim.md) (`method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim`) alternative to this
