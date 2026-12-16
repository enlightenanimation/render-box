# Set a restrained type system with measure, wrapping and OpenType checks

Method · `method:set-a-restrained-type-system-with-measure-wrapping-and-opentype-checks`

Typography as restraint: a sensible scale, comfortable spacing and line length, contrast, variable font axes and OpenType features, wrapping, truncation and punctuation handled per role (label, table cell, headline, article).

- Source: https://github.com/genex-games/genex-desktop/blob/f33e5bc13337ac0c086447a86b00eec00d6d9e66/.agents/skills/better-typography/SKILL.md
- First published 2026-10-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/genex-games/genex-desktop)
- Also called: opentype features, text wrapping css, type scale
- 'type scale' also names, in rank order: `method:size-slide-text-boxes-from-a-line-height-table`

## When to use

Text in a product feels off or breaks across contexts.

## Decide

Choose per role; prefer one well-tuned family; use OpenType features (tabular numbers in tables) before new fonts.

## Inputs

Current fonts, CSS, representative text.

## Method

Pick fonts; set scale and leading; set measure; enable variable axes and features; set wrapping (balance/pretty), truncation and punctuation; check accessibility (zoom, contrast).

## Expected artifact

Updated type CSS/tokens.

## Check

Real copy renders without overflow at every breakpoint; numbers align in tables.

## Failure clue

Too many families; adjacent sizes too close to carry different roles.

## Provenance

genex-games/genex-desktop .agents/skills/better-typography/SKILL.md and .claude/skills/better-typography/*.md (from jakubkrehel/skills)

## Links

- part of [Genex Desktop](../repo/genex-games--genex-desktop.md) (`repo:genex-games/genex-desktop`): method:set-a-restrained-type-system-with-measure-wrapping-and-opentype-checks provenance names 'genex games genex desktop'
