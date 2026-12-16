# Prompt logos, icons and identity mockups from style and industry tables

Method · `method:prompt-logo-icon-and-identity-mockups-from-style-and-industry-tables`

Pick a logo or icon style and colour psychology from searchable tables keyed by industry, then fill a fixed prompt skeleton with style keywords, palette, technical requirements and negatives; for identity mockups add deliverable, material, context and lighting modifiers.

- Source: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/a3cceff753ff78e86908584bf1c36e4fbfb4365b/.claude/skills/design/references/logo-prompt-engineering.md
- First published 2025-11-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill)
- Also called: CIP mockup, corporate identity mockup, icon design prompt, logo generation prompt

## When to use

A brand needs a logo concept, an icon set or identity mockups from an image model.

## Decide

Style from the industry table, not taste; always include the negative list; vector-style for logos, photographic for mockups.

## Inputs

Brand name, industry, mood words, palette, deliverable list.

## Method

Search the style and industry tables, choose one style and palette. Logo: structure the prompt as brand and industry, visual description, style keywords, colours, requirements (scalable, flat, single mark) plus a fixed negative list. Mockup: base sentence naming deliverable, brand, style, colours, typography, logo placement, materials and finish, then deliverable, style, lighting and context modifiers and quality terms. Generate several, pick, vectorise the chosen mark.

## Expected artifact

Logo candidates, an SVG mark, identity mockup images per deliverable.

## Check

Mark reads at 16px and in one colour; brand name spelled correctly in mockups; palette matches.

## Failure clue

Misspelled text in mockups, busy multi-logo outputs, photoreal render where a flat mark was wanted.

## Provenance

nextlevelbuilder/ui-ux-pro-max-skill .claude/skills/design/references/{logo-prompt-engineering.md,cip-prompt-engineering.md}, data/{logo,cip,icon}/*.csv

## Links

- part of [ui-ux-pro-max-skill](../repo/nextlevelbuilder--ui-ux-pro-max-skill.md) (`repo:nextlevelbuilder/ui-ux-pro-max-skill`): method:prompt-logo-icon-and-identity-mockups-from-style-and-industry-tables provenance names 'nextlevelbuilder ui ux pro max skill'
- uses [PNG](../format/png.md) (`format:png`): read in nextlevelbuilder/ui-ux-pro-max-skill at a3cceff753ff: .claude/skills/design/data/cip/deliverables.csv names 'png'
- uses [SVG](../format/svg.md) (`format:svg`): method:prompt-logo-icon-and-identity-mockups-from-style-and-industry-tables expected_artifact names 'svg'
