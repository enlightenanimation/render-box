# Read a design brief as bound and open axes

Method · `method:read-a-design-brief-as-bound-and-open-axes`

Record the request axis by axis (action, size, form, facade, pieces, openings, style, materials, source, dressing): what the person stated binds the work exactly; what they left open is design latitude the agent fills with intent.

- Source: https://github.com/pascalorg/editor/blob/a0760e52f2de55944202a1d5e43e2fe1ba66b71a/packages/mcp/src/prompts/scene-guidance.ts
- First published 2025-10-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pascalorg/editor)
- Also called: bound vs open requirements, brief parsing, design brief axes

## When to use

An agent receives a short creative brief and must decide what to keep literal and where to design.

## Decide

Stated facts (counts, sizes, a single room, catalogue only) are constraints; unstated axes get a design statement, not a default catalogue answer; ask only when a choice would change the project.

## Inputs

The brief; the list of axes; available sources (catalogue, procedural designs, authored objects).

## Method

For each axis write either the person's own words as a bound or a one-line design statement. Make downstream placement tools read that record. Act on clear concrete requests without clarifying questions. Use technical defaults only for thicknesses, clearances and heights.

## Expected artifact

A design-brief record that later tools follow.

## Check

A request for one bedroom yields one bedroom; open axes show deliberate choices (massing, roofs, finishes) rather than defaults.

## Failure clue

Agent inflating a bounded request; agent returning a bland default for open axes; asking questions the brief already answered.

## Provenance

pascalorg/editor packages/mcp/src/prompts/scene-guidance.ts @a0760e52

## Links

- part of [Pascal Editor](../repo/pascalorg--editor.md) (`repo:pascalorg/editor`): method:read-a-design-brief-as-bound-and-open-axes provenance names 'pascalorg editor'
