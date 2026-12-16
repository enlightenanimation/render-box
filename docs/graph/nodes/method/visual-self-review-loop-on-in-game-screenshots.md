# Visual self-review loop on in-game screenshots

Method · `method:visual-self-review-loop-on-in-game-screenshots`

An implementing agent captures real in-game screenshots with a browser script, reads the pixels, lists mismatches against the issue and design docs, fixes and recaptures until nothing obvious differs.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/implement.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: look at the pixels, screenshot loop, visual acceptance, visual self review

## When to use

Any agent change a player can see: effects, UI, locations, models, animation.

## Decide

Judge the look from captured frames of the running game, never from code; with a reference image, compare from its view and stop after three rounds or when no player-visible difference remains.

## Inputs

The running game, a Playwright capture script, the issue and plan, design and UI docs, optional reference images.

## Method

1) Play the affected path and capture start, active, end and side views. 2) Read every image. 3) Compare with the issue, plan and docs (UI changes also run the UI principle tests). 4) Write each mismatch in plain words: placeholder shapes, wrong direction or placement, scale, ground readability, missing states. 5) Fix, recapture, compare again. Motion needs short playback or frames at successive simulation points.

## Expected artifact

Screenshots plus .factory/approval.json and an ordered evidence manifest the approval post shows.

## Check

A read-only checker reports a missing approval file and every image the post would drop (bad path, not PNG/JPEG/WebP, over 10 MB, duplicate, past the tenth).

## Failure clue

Claiming done from code reading; a perfect circle or plain box where art was asked; effect placed ahead when the issue said behind.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/implement.md ; factory/docs/evidence.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:visual-self-review-loop-on-in-game-screenshots provenance names 'roam game org road machiners'
- requires [Playwright](../tool/playwright.md) (`tool:playwright`): method:visual-self-review-loop-on-in-game-screenshots inputs names 'playwright'
