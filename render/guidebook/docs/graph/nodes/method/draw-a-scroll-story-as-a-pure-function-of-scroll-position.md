# Draw a scroll story as a pure function of scroll position

Method · `method:draw-a-scroll-story-as-a-pure-function-of-scroll-position`

Map scrollY to P = step index plus fraction; every mark on the pinned canvas changes over a window of P, so scrolling back replays the picture in reverse with no stored state.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/references/films/scroll.md
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: pinned canvas story, scroll-driven graphic, scrollytelling
- 'scrollytelling' also names, in rank order: `skill:render-box-interactive-piece`, `method:build-a-pop-up-papercraft-scrollytelling-diorama`, `method:turn-a-long-story-into-a-scroll-driven-page-with-one-renderer`

## When to use

A film's material (maps, numbers, pictures) should be read at the reader's pace on a phone, sound off.

## Decide

Use a scroll page when the reader needs to stop and look; use a film when the argument needs a voice.

## Inputs

The film's script, pictures and data; a list of steps.

## Method

1) Split text into step cards. 2) Compute P from scroll alone. 3) Write each scene as a function of windows of P. 4) Test that scrolling down passes every step in order and scrolling up redraws the same P identically, in Chromium and Firefox, desktop and a 390 px phone.

## Expected artifact

One static page with its own player.

## Check

Two-browser, two-size test: same P gives the same picture both directions; no console errors or missing files.

## Failure clue

State mutated during scroll making reverse playback differ.

## Provenance

DozenTwelve/Papermorph references/films/scroll.md, assets/templates/scroll/lib/scroll.js, assets/templates/scroll/e2e.py

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:draw-a-scroll-story-as-a-pure-function-of-scroll-position provenance names 'dozentwelve papermorph'
