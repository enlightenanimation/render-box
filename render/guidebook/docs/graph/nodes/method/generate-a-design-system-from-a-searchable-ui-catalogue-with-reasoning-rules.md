# Generate a design system from a searchable UI catalogue with reasoning rules

Method · `method:generate-a-design-system-from-a-searchable-ui-catalogue-with-reasoning-rules`

Before writing UI, query a local catalogue of styles, palettes, font pairs and UX rules with one dominant intent, apply product reasoning rules, and persist a master design file with page overrides and exported tokens.

- Source: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/a3cceff753ff78e86908584bf1c36e4fbfb4365b/.claude/skills/ui-ux-pro-max/SKILL.md
- First published 2025-11-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill)
- Also called: DTCG tokens, design system generator, design tokens export, ui style search, ui-ux-pro-max

## When to use

A new page or product needs a coherent visual direction, or a UI bug needs a specific UX rule, and the agent would otherwise fall back on its default look.

## Decide

Pick the smallest search mode: whole design system for a new product, one domain for a targeted concern, one stack for implementation detail; never assume a stack, detect it from project files.

## Inputs

Product type, audience and context, 2-5 style keywords, detected stack, optional existing MASTER file.

## Method

Build each query around one intent with one constraint; check the returned domain and top hit fit the product; retry once with a narrower query, else say no verified match. For a new product run the design-system mode, which merges product, style, colour, landing and type matches through reasoning rules and lists anti-patterns. Persist to a master file plus per-page override files (read an existing master first; never overwrite without permission), export tokens as DTCG JSON or CSS custom properties, and render a static preview page. Search accessibility issues by one observable outcome at a time.

## Expected artifact

design-system/<project>/MASTER.md, pages/<page>.md overrides, tokens.json or tokens.css, preview.html.

## Check

Top result names the right domain and product; tokens parse; preview renders; priority checklist (contrast 4.5:1, 44px targets, reduced motion) passes on the built page.

## Failure clue

Generic results applied to a specific WCAG criterion, a silently assumed stack, a master overwritten and prior decisions lost, raw hex copied by hand instead of tokens.

## Provenance

nextlevelbuilder/ui-ux-pro-max-skill .claude/skills/ui-ux-pro-max/SKILL.md, scripts/search.py, design_system.py, data/*.csv

## Links

- part of [ui-ux-pro-max-skill](../repo/nextlevelbuilder--ui-ux-pro-max-skill.md) (`repo:nextlevelbuilder/ui-ux-pro-max-skill`): method:generate-a-design-system-from-a-searchable-ui-catalogue-with-reasoning-rules provenance names 'nextlevelbuilder ui ux pro max skill'
- uses [CSS](../format/css.md) (`format:css`): method:generate-a-design-system-from-a-searchable-ui-catalogue-with-reasoning-rules method names 'custom properties'
- uses [HTML](../format/html.md) (`format:html`): method:generate-a-design-system-from-a-searchable-ui-catalogue-with-reasoning-rules expected_artifact names 'html'
- uses [JSON](../format/json.md) (`format:json`): method:generate-a-design-system-from-a-searchable-ui-catalogue-with-reasoning-rules method names 'json'

## Linked from

- [Graded relevance regression gate for a catalogue search](../verifier/graded-relevance-regression-gate-for-a-design-catalogue-search.md) (`verifier:graded-relevance-regression-gate-for-a-design-catalogue-search`) verifies this
