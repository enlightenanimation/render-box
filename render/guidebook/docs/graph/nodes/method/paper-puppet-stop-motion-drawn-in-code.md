# Animate paper puppets drawn in code with a stop-motion look

Method · `method:paper-puppet-stop-motion-drawn-in-code`

Characters are SVG paper pieces pinned at joints with a shared paper filter; a pose is a set of numbers; motion runs on a 12 fps clock on twos in front of baked set bitmaps.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/references/picture-books/puppets.md
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: cut-out animation, paper puppets, south park style puppets, stop motion in svg
- 'cut out animation' also names, in rank order: `style:2d-cut-out-and-rigged-puppet`

## When to use

A short story film needs many varied character actions without a rig or a video model.

## Decide

Pick one puppet kind per book (front-facing round heads, profile storybook figures, or figures lifted from a scanned book) and keep sets static and baked.

## Inputs

Story script, cast list, chosen look; optional scanned pages to lift figures from.

## Method

1) Build each figure from paper pieces with pivots. 2) Express actions as pose keys interpolated on a 12 fps clock. 3) Bake heavy-filtered sets to WebP once. 4) Drive mouths from narration word times. 5) Check spacing with onion-skin strips and stillness with frame differencing.

## Expected artifact

A puppet scene page that plays as a pure function of time.

## Check

Strips show planted feet and props staying in hands; still-stretch report flags no dead acting beats.

## Failure clue

Puppets breathing but not acting; filters on large layers every frame dropping frame rate.

## Provenance

DozenTwelve/Papermorph references/picture-books/puppets.md, assets/templates/picture-book/lib/cast.js and paper.js

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:paper-puppet-stop-motion-drawn-in-code provenance names 'dozentwelve papermorph'
- uses [SVG](../format/svg.md) (`format:svg`): method:paper-puppet-stop-motion-drawn-in-code summary names 'svg'
