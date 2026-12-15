# Stress a UI with worst-case data behind a toggle

Method · `method:stress-a-ui-with-worst-case-data-behind-a-toggle`

Render a component with worst-case data (long or unbreakable strings, one-letter names, missing fields, huge counts, zero items, non-Latin text, emoji, extreme numbers) behind a toggle and report every break with its fix.

- Source: https://github.com/emilkowalski/skills/blob/f2a50de0df80919bea4a498af1c7d2b38bce5ebf/skills/break-ui/SKILL.md
- First published 2026-03-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/emilkowalski/skills)
- Also called: break the UI, edge-case data

## When to use

A component or screen is about to ship.

## Decide

Test layouts against data extremes, not pleasant samples.

## Inputs

Component, data schema.

## Method

Build worst-case fixtures per field; add demo/worst-case toggle; render; screenshot; list breaks and fixes.

## Expected artifact

Break report and fixes.

## Check

Toggle to worst case and see no overflow or clipping.

## Failure clue

Fixes that truncate meaningful data.

## Provenance

emilkowalski/skills skills/break-ui/SKILL.md

## Links

- part of [Emil Kowalski skills](../repo/emilkowalski--skills.md) (`repo:emilkowalski/skills`): method:stress-a-ui-with-worst-case-data-behind-a-toggle provenance names 'emilkowalski skills'

## Linked from

- [Harden a UI against extreme content, errors and locales](harden-a-ui-against-extreme-content-errors-and-locales.md) (`method:harden-a-ui-against-extreme-content-errors-and-locales`) alternative to this
- [Render a component in every reachable state on a scratch page](render-a-component-in-every-reachable-state-on-a-scratch-page.md) (`method:render-a-component-in-every-reachable-state-on-a-scratch-page`) alternative to this
