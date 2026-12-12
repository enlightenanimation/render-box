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

A Graphviz DOT graph to out/graph.<svg|png|pdf>; layout dot (default) for hierarchies, neato or fdp for networks. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [graphviz](../tool/graphviz.md) (`tool:graphviz`): ops.py row graphviz.render: its guidance names Graphviz

## Linked from

- [render-box-documents-diagrams](../skill/render-box-documents-diagrams.md) (`skill:render-box-documents-diagrams`) uses this
