# Fit a game viewport by contain letterbox or responsive content rect

Method · `method:fit-a-game-viewport-by-contain-letterbox-or-responsive-content-rect`

Inspect the entry, existing adaptation and input mapping, pick a design surface and one scale policy (contain with bars by default, responsive rect for UI-heavy games, crop only when accepted), never scale axes independently, and verify on several aspect ratios.

- Source: https://github.com/ippclub/dora-ssr/blob/203225a71f1627b59ee3c35c3b25e04d78a5e1e3/Assets/Doc/skills/screen-adaptation/SKILL.md
- First published 2016-12-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/IppClub/Dora-SSR)
- Also called: aspect ratio fit, letterbox, responsive game ui, safe area, screen adaptation
- 'letterbox' also names, in rank order: `style:anamorphic-widescreen-cinema`
- 'safe area' also names, in rank order: `method:build-mobile-threejs-games`

## When to use

A game, HUD or menu must work in desktop windows, phones and rotated screens.

## Decide

Default 1920x1080 landscape or 1080x1920 portrait; contain unless the layout can reflow; do not add a second fit if the view already equals the content area.

## Inputs

Entry file, root nodes, design size, input handling, project memory decisions.

## Method

Search for existing size and safe-area handling; identify design size and origin; choose policy and implementation shape (camera zoom for scene-only, content rect for UI); convert input through the same transform; state assumed defaults; test at several window sizes and orientations.

## Expected artifact

A game that keeps its aspect with bars or reflowed UI and correct hit areas.

## Check

Screenshots at multiple aspect ratios show no stretch; taps land on the intended controls.

## Failure clue

Stretched sprites, double letterbox, touch targets drifting after resize.

## Provenance

IppClub/Dora-SSR@203225a7 Assets/Doc/skills/screen-adaptation/SKILL.md

## Links

- part of [Dora SSR](../repo/ippclub--dora-ssr.md) (`repo:ippclub/dora-ssr`): method:fit-a-game-viewport-by-contain-letterbox-or-responsive-content-rect provenance names 'ippclub dora ssr'
