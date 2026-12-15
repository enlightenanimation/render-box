# graphviz.render

Render Box operation · `op:graphviz.render`

A Graphviz DOT graph to out/graph.<svg|png|pdf>; layout dot (default) for hierarchies, neato or fdp for networks.

- Source: ops.py (OPS['graphviz.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: DOT diagram, dependency graph, graphviz.render, 关系图绘制
- 'dependency graph' also names, in rank order: `method:hash-the-inputs-each-artifact-reads-to-mark-staleness`

## Guidance

A Graphviz DOT graph to out/graph.<svg|png|pdf>; layout dot (default) for hierarchies, neato or fdp for networks. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for DOT graphs with automatic layout. Not for Mermaid text: use mermaid.render.

## Choice

- Best for: DOT graphs with automatic layout
- Not for: Mermaid text
- Instead: `mermaid.render`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['graphviz.render'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['graphviz.render'] params and guidance
- Evidence (instead, row): ops.py OPS['mermaid.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [graphviz](../tool/graphviz.md) (`tool:graphviz`): ops.py row graphviz.render: its guidance names Graphviz

## Linked from

- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-documents-diagrams](../skill/render-box-documents-diagrams.md) (`skill:render-box-documents-diagrams`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-infographic-and-diagram](../skill/render-box-infographic-and-diagram.md) (`skill:render-box-infographic-and-diagram`) uses this
- [render-pipeline-data-infographic](../skill/render-pipeline-data-infographic.md) (`skill:render-pipeline-data-infographic`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [A Technique for Drawing Directed Graphs](https://graphviz.org/documentation/TSE93.pdf) · Reviewed 2026-12-12 · For graphviz.render, use the dot layout and change rankdir within otherwise identical DOT inputs. Compare crossings on the final routed edges.
  **Limit** · A crossing heuristic gives no guarantee of the global minimum. Measure the final routed curves and exclude shared endpoints consistently.
- [Graphviz command-line layout and output selection](https://graphviz.org/doc/info/command.html) · Reviewed 2026-12-12 · graphviz.render maps layout to -K and format to -T on dot, defaulting to dot layout and SVG. The wrapper passes dpi as a graph attribute for PNG or PDF.
  **Limit** · The wrapper refuses dpi with SVG. Its supported layouts and formats are a subset of upstream combinations.
