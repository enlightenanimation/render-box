# Polish UI motion by usage-matched duration tokens

Method · `method:polish-ui-motion-by-usage-matched-duration-tokens`

Audit existing UI motion against a token scale (duration, distance, scale, blur, easing) matched to what each motion does, with open/close asymmetry, hover in/out, stagger totals and intent delays.

- Source: https://github.com/jakubantalik/transitions.dev/blob/9f8db05e4df868e45392defb0e5a4a1cf75693c7/skills/transitions-polish/SKILL.md
- First published 2026-04-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/Jakubantalik/transitions.dev)
- Also called: UI animation polish, motion tokens, transition durations

## When to use

A web UI's transitions feel janky or inconsistent.

## Decide

Match on usage, never the nearest number; symmetric motions (tabs, accordion, page slide, swaps) keep one duration both ways.

## Inputs

Stylesheets, inline styles, CSS-in-JS and arbitrary Tailwind values.

## Method

Scan every motion value; infer each one's usage; map to tokens (e.g. dropdown/modal open 250 ms close 150 ms, panel 400/350, stagger 40 ms per item with total under ~300 ms, 80 ms intent delay for tooltips); fix off-usage values.

## Expected artifact

Token-aligned motion diff and a review list.

## Check

Every motion maps to a usage token; asymmetry and stagger rules hold.

## Failure clue

Close slower than open; long staggers delaying the last item.

## Provenance

jakubantalik/transitions.dev skills/transitions-polish/SKILL.md

## Links

- part of [transitions.dev](../repo/jakubantalik--transitions.dev.md) (`repo:jakubantalik/transitions.dev`): method:polish-ui-motion-by-usage-matched-duration-tokens provenance names 'jakubantalik transitions dev'
- verifies [CSS](../format/css.md) (`format:css`): method:polish-ui-motion-by-usage-matched-duration-tokens inputs names 'css'
