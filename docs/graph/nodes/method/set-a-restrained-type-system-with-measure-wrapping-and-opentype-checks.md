# Set a restrained type system with measure, wrapping and OpenType checks

Method · `method:set-a-restrained-type-system-with-measure-wrapping-and-opentype-checks`

Typography as restraint: a sensible scale, comfortable spacing and line length, contrast, variable font axes and OpenType features, wrapping, truncation and punctuation handled per role (label, table cell, headline, article).

- Source: https://github.com/genex-games/genex-desktop/blob/main/.agents/skills/better-typography/SKILL.md
- Also called: opentype features, text wrapping css, type scale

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

- part of [Genex Desktop](../repo/genex-games--genex-desktop.md) (`repo:genex-games/genex-desktop`)
