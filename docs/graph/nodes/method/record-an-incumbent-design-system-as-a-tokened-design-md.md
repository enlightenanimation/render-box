# Record an incumbent design system as a tokened DESIGN.md

Method · `method:record-an-incumbent-design-system-as-a-tokened-design-md`

Write DESIGN.md at the project root in the DESIGN.md format: YAML tokens (normative) followed by fixed prose sections, extracted from the existing code, so later agents stay on-brand; separately consolidate repeated patterns into shared components.

- Source: https://github.com/pbakaus/impeccable/blob/5086aca52af224e1a9d90d1155ab919381c6077c/.claude/skills/impeccable/reference/document.md
- First published 2025-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pbakaus/impeccable)
- Also called: design system extraction, design tokens
- 'design tokens' also names, in rank order: `skill:render-box-ui-screen-and-design-system`, `method:layer-design-tokens-primitive-semantic-component`, `method:crosswalk-extracted-tokens-onto-a-design-system`, `method:turn-reference-looks-into-a-code-drawable-style-preset`

## When to use

A project has a look but no machine-readable record of it, or patterns are duplicated.

## Decide

Record what exists rather than inventing; tokens win over prose; ask before creating a design system where none exists.

## Inputs

Stylesheets, tokens, components, screenshots.

## Method

Inventory colours, type, spacing, radii, shadows, motion from code; write tokens to frontmatter and sections in order; for extract, find repeated components and tokens and move them into the system with consistent naming; run doctor to catch drift later.

## Expected artifact

DESIGN.md (+ sidecar JSON) and consolidated components.

## Check

Tokens resolve to values used in code; prose agrees with tokens.

## Failure clue

A DESIGN.md that describes an aspirational look not in the code.

## Provenance

pbakaus/impeccable .claude/skills/impeccable/reference/document.md, extract.md, doctor.md; .claude/agents/impeccable-documenter.md

## Links

- part of [impeccable](../repo/pbakaus--impeccable.md) (`repo:pbakaus/impeccable`): method:record-an-incumbent-design-system-as-a-tokened-design-md provenance names 'pbakaus impeccable'
