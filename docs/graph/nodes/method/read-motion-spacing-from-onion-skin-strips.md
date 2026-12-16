# Read motion spacing from onion-skin strips of one shot

Method · `method:read-motion-spacing-from-onion-skin-strips`

Overlay a shot's frames at small time steps with later ones stronger: even gaps mean even speed, bunched ghosts mean easing, a jump means a pop; under a pan, reframe to the set to expose foot sliding.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/scripts/strip.py
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: foot slide check, motion strip, onion skin, spacing check
- 'foot slide check' also names, in rank order: `verifier:read-only-pixel-sprite-critique`

## When to use

Checking whether code-driven animation moves with weight and timing, without watching it live.

## Decide

Overlay only within one shot; use set-space framing when the camera moves.

## Inputs

A seekable page or renderer, a beat and a time range.

## Method

Seek the beat every 0.1-0.25 s, capture frames, composite them with rising opacity into one image (optionally a motion WebP), inspect gaps between ghosts, fix easing or pops, re-strip.

## Expected artifact

Strip images and onion-skin composites per shot.

## Check

Ghost spacing matches the intended easing; planted contacts stay sharp.

## Failure clue

Onion skins spanning a cut read as nonsense; a pan hides foot sliding unless frames are re-framed to the set.

## Provenance

DozenTwelve/Papermorph scripts/strip.py, references/core/review.md

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:read-motion-spacing-from-onion-skin-strips provenance names 'dozentwelve papermorph'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in dozentwelve/papermorph at f8b453fbeee7: .claude/skills/papermorph/references/core/review.md names 'playwright'
