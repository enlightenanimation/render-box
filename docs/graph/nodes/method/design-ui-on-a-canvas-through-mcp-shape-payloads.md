# Design UI on a canvas through MCP shape payloads

Method · `method:design-ui-on-a-canvas-through-mcp-shape-payloads`

Translate a UI description into nested layout groups and shapes sent through an insert-shapes tool, following the canvas's schema, data-type micro-formats and an 8px grid token set.

- Source: https://github.com/evolus/pencil/blob/d132b7e50aeff4c6c85f936eb3cf9cc79218fcd7/app/tools/mcp/kb/skills/pencil-designer/SKILL.md
- First published 2014-06-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/evolus/pencil)
- Also called: mockup agent, pencil mcp, ui wireframe

## When to use

An agent must draw wireframes or mockups in a desktop prototyping canvas.

## Decide

Composable layout groups with gap and padding over absolute placement.

## Inputs

Description; schema, shape and data-type references; design tokens.

## Method

Read the required references; plan hierarchy; compute sizes on the grid; send shape payloads; check id maps returned; adjust.

## Expected artifact

A design on the canvas.

## Check

Payload validates against the schema; elements sit on the 8px grid.

## Failure clue

Wrong property micro-format (colour, font string) silently ignored.

## Provenance

evolus/pencil app/tools/mcp/kb/skills/pencil-designer/SKILL.md

## Links

- part of [pencil](../repo/evolus--pencil.md) (`repo:evolus/pencil`): method:design-ui-on-a-canvas-through-mcp-shape-payloads provenance names 'evolus pencil'
