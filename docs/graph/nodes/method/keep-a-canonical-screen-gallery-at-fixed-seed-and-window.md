# Keep a canonical screen gallery at a fixed seed and window

Method · `method:keep-a-canonical-screen-gallery-at-fixed-seed-and-window`

A checked-in set of named screenshots of every game screen, all rendered on one seed, language and smallest supported window, that agents read before rendering and rerender by name after a visual change.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/docs/screens/README.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: screenshot gallery, ui reference screens, visual baseline

## When to use

Agents need to know how screens look without launching the game, and visual changes need comparable before and after images.

## Decide

Fix seed, language, resolution and starting choices for every image; render only states the gallery lacks.

## Inputs

A running dev server, a screens command taking names.

## Method

List each screen with one line on its state; rerender the named images after a change; print layout faults while capturing.

## Expected artifact

game/docs/screens/*.jpg plus their README index.

## Check

Layout-fault output is empty; diffs show only the intended screens changed.

## Failure clue

Images captured at different seeds or sizes that cannot be compared.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/docs/screens/README.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:keep-a-canonical-screen-gallery-at-fixed-seed-and-window provenance names 'roam game org road machiners'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in roam-game-org/road-machiners at 29f6415f67c2: game/CLAUDE.md names 'playwright'
