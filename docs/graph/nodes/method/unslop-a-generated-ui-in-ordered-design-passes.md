# Unslop a generated UI in ordered design passes

Method · `method:unslop-a-generated-ui-in-ordered-design-passes`

Audit an AI-looking interface for known tells, set a five-line direction from the product, then fix it in nine passes in fixed order (spacing, colour, icons, copy, type, layout, details, visuals, motion), keeping one rich element and quiet chrome.

- Source: https://github.com/heydamir/unslop/blob/8091f22aaf303843caf45528541f746b4767e3de/skills/unslop/SKILL.md
- First published 2026-10-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/heydamir/unslop)
- Also called: ai slop ui, design redline, unslop, vibecoded ui polish
- 'unslop' also names, in rank order: `repo:heydamir/unslop`

## When to use

A model-built dashboard, app or landing page looks generic: gradients, glows, emoji labels, uneven spacing.

## Decide

Choose heavy, polish or no-change mode from the audit; do not restyle a good screen.

## Inputs

The screen code or a saved snapshot and screenshot of the live page; the product itself.

## Method

Look at the rendered screen. List every tell with its location. Decide the mode. Write the direction and ask before editing. Apply passes in order across the whole screen, finishing each before the next; put colour and craft into one or two content moments and keep navigation, buttons and labels neutral.

## Expected artifact

A redesigned screen in code with the same features and content order.

## Check

Render before and after; rerun the tell checklist and confirm none remain and one bright element carries the screen.

## Failure clue

Clean but anonymous result: no direction tied to the product; regressions: passes applied piecemeal per component instead of whole screen.

## Provenance

https://github.com/heydamir/unslop/blob/main/skills/unslop/SKILL.md

## Links

- part of [unslop](../repo/heydamir--unslop.md) (`repo:heydamir/unslop`): method:unslop-a-generated-ui-in-ordered-design-passes provenance names 'heydamir unslop'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in heydamir/unslop at 8091f22aaf30: README.md names 'playwright'
