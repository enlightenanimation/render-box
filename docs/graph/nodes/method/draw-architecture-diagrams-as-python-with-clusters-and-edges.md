# Draw architecture diagrams as Python with clusters and edges

Method · `method:draw-architecture-diagrams-as-python-with-clusters-and-edges`

Describe a system diagram in Python: a diagram context, provider nodes (cloud, on-prem, C4, custom icons), clusters for grouping and edge operators for flow, rendered through Graphviz to an image.

- Source: https://github.com/mingrammer/diagrams
- Also called: cloud architecture diagram python, diagrams as code, mingrammer diagrams

## When to use

An agent must draw a system or cloud architecture picture that stays editable as code.

## Decide

Use clusters for boundaries and edge labels or styles for flow types; custom node for missing icons.

## Inputs

Component list and connections.

## Method

Open a Diagram context with name, direction and output format; create nodes; group with Cluster; connect with >> << - and Edge for label, colour, style; render.

## Expected artifact

PNG or SVG diagram plus its Python source.

## Check

Render succeeds; every component appears once; flows point the right way.

## Failure clue

Layout tangles from many crossing edges; missing icon classes.

## Provenance

mingrammer/diagrams docs/guides (diagram, node, cluster, edge)

## Links

- part of [diagrams](../repo/mingrammer--diagrams.md) (`repo:mingrammer/diagrams`)
- requires [graphviz](../tool/graphviz.md) (`tool:graphviz`)
- uses [PNG](../format/png.md) (`format:png`)
- uses [SVG](../format/svg.md) (`format:svg`)
