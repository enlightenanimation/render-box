# mermaid.render

Render Box operation · `op:mermaid.render`

A Mermaid diagram (.mmd text) to out/diagram.<svg|png|pdf> with mermaid-cli in Chrome.

- Source: ops.py (OPS['mermaid.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: Mermaid flowchart, mermaid.render, sequence diagram, 流程图渲染
- 'sequence diagram' also names, in rank order: `method:sanitize-mermaid-source-before-calling-a-diagram-renderer`

## Guidance

A Mermaid diagram (.mmd text) to out/diagram.<svg|png|pdf> with mermaid-cli in Chrome. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): ops.py row mermaid.render: its guidance names Chrome
- uses [mermaid-cli](../tool/mermaid-cli.md) (`tool:mermaid-cli`): ops.py row mermaid.render: its guidance names Mermaid

## Linked from

- [Draw Excalidraw diagrams from a bound scene script](../method/draw-excalidraw-diagrams-from-a-bound-scene-script.md) (`method:draw-excalidraw-diagrams-from-a-bound-scene-script`) alternative to this
- [oh-my-mermaid](../repo/oh-my-mermaid--oh-my-mermaid.md) (`repo:oh-my-mermaid/oh-my-mermaid`) uses this
- [render-box-documents-diagrams](../skill/render-box-documents-diagrams.md) (`skill:render-box-documents-diagrams`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Mermaid flowchart syntax guide](https://mermaid.js.org/syntax/flowchart.html) · Reviewed 2026-12-12 · For mermaid.render, freeze the Unicode labels and subgraphs in the source and verify each expected label in the rendered diagram.
  **Limit** · Valid syntax cannot ensure legibility. Pin fonts and viewport width and check clipping and text overlap after layout.
- [Mermaid CLI input, theme and background options](https://github.com/mermaid-js/mermaid-cli) · Reviewed 2026-12-12 · mermaid.render invokes mmdc on the supplied diagram with theme and background, plus width and scale when provided. SVG is the default format.
  **Limit** · The worker selects browser configuration. A successful export alone does not establish label fit or legibility.
