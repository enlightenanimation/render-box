# Cut a one-frame match-cut promo on a fixed geometric anchor

Method · `method:geometric-anchor-match-cut-promo`

Music first, then shots that all share one anchor (a horizon arc tangent or a circle centre at frame centre), cut on single frames with momentum relays, escalating type and a seamless loop, gated by scripted QA.

- Source: https://github.com/win-hao/music-mv/blob/cb36ccb0b01bd2382f74c4fe08df06634f1c7ba3/claude-promo/SKILL.md
- First published 2026-10-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/wish-motion/skills)
- Also called: claude style promo, concentric circle match cut, horizon arc edit, match cut promo

## When to use

A 15-30 s brand promo of many quick cuts that must feel like one continuous move.

## Decide

Lock the anchor point at (50%, 50%) for every shot; allow radius or diameter to vary; zero dissolves; type steps up one size per cut and never shrinks back.

## Inputs

One-line theme, music skeleton (three-note motive, sustained root, cliff stop), 20-23 shots, anchor mode arc or circle.

## Method

1) Fix the sentence and the last frame that answers it. 2) Build the music: zero intro, one moving line, cliff-drop silence at the title. 3) Design shots in light/dark pairs with about a quarter in another medium. 4) Generate and align to the anchor, rejecting tangent tilt above 3 degrees. 5) Assemble with hard cuts at 60 fps, gaze or rotation relays, last frame returning to frame 0. 6) Stop for approval at theme, storyboard, alignment sheet and first cut. 7) Run the QA script before delivery.

## Expected artifact

A looping 1920x1080 60 fps promo with a sidecar QA report.

## Check

QA: contact sheet, loop PSNR between last and first frame, audio drop depth and loudness, consistent rotation direction.

## Failure clue

Visible jump at the loop seam, drifting anchor, dissolves creeping in, text jumping to avoid an element.

## Provenance

https://github.com/win-hao/music-mv (claude-promo/SKILL.md)

## Links

- part of [music-mv](../repo/win-hao--music-mv.md) (`repo:win-hao/music-mv`): method:geometric-anchor-match-cut-promo provenance names 'win hao music mv'

## Linked from

- [Loop-seam PSNR, anchor and audio-drop QA for a match-cut promo](../verifier/match-cut-promo-loop-and-audio-drop-qa.md) (`verifier:match-cut-promo-loop-and-audio-drop-qa`) verifies this
