# Polish UI details, layout and copy with a small detail catalogue

Method · `method:polish-ui-details-layout-and-copy-with-a-small-detail-catalogue`

A reference of compounding details with values: concentric radii, optical alignment, surface depth, icon transitions, enter/exit motion, hit areas; layout grouping, alignment and RTL stress; brief, consistent interface copy.

- Source: https://github.com/genex-games/genex-desktop/blob/f33e5bc13337ac0c086447a86b00eec00d6d9e66/.agents/skills/better-ui/SKILL.md
- First published 2026-10-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/genex-games/genex-desktop)
- Also called: concentric radius, interface copy, ui polish

## When to use

A UI works but feels unfinished.

## Decide

Fix in the project's own stack and tokens; layout must survive resize, translation and mirroring.

## Inputs

The UI code and its tokens.

## Method

Review slowly against the catalogue (radii, alignment, depth, icons, motion, hit areas); restructure layout by grouping and reading order, then resize, translate and mirror it; rewrite copy for clarity and consistency.

## Expected artifact

Polished components and copy.

## Check

Layout holds at narrow widths, long translations and RTL; hit areas meet minimums.

## Failure clue

Clever copy; inconsistent radii between nested surfaces.

## Provenance

genex-games/genex-desktop .agents/skills/better-ui, better-layout, better-writing SKILL.md and .claude/skills references (from jakubkrehel/skills)

## Links

- part of [Genex Desktop](../repo/genex-games--genex-desktop.md) (`repo:genex-games/genex-desktop`): method:polish-ui-details-layout-and-copy-with-a-small-detail-catalogue provenance names 'genex games genex desktop'
