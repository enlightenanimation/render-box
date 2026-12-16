# Cost UX interactions with pointing and choice time models

Method · `method:cost-ux-interactions-with-pointing-and-choice-time-models`

Write a screen-state diagram for a game, count clicks, pointer travel, options and words for each core action, size targets with a pointing-time model and cap visible options with a choice-time model, and script the first minute.

- Source: https://github.com/hkuds/game-anything/blob/a53cb0a3939c64a8fc17550e84899c29829fb58f/harness/skills/ga-ux-flow/SKILL.md
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/Game-Anything)
- Also called: fitts law, game ux flow, hick law, hud hierarchy, onboarding script

## When to use

A game's interface or onboarding loses newcomers, or a flow document is needed before building UI.

## Decide

Core action one click or key; repeated actions at most two; information arrives one decision before it is needed; never more than one modal over play.

## Inputs

Core loop and first-minute design, level data, requirements.

## Method

List every screen and in-play state with triggers. Cost each core action. Map eye flow and information per moment. Script the first minute second by second and five minutes by beat. Build to the flow document, then review at four screen sizes including phone portrait and landscape, fixing all P0-P2 issues.

## Expected artifact

design/flow.md plus a UX review.

## Check

Measured first purposeful action time; checklist at four viewports clean.

## Failure clue

Warnings shown after a meter crosses failure; replay button off-screen on a phone.

## Provenance

HKUDS/Game-Anything harness/skills/ga-ux-flow/SKILL.md

## Links

- part of [Game-Anything](../repo/hkuds--game-anything.md) (`repo:hkuds/game-anything`): method:cost-ux-interactions-with-pointing-and-choice-time-models provenance names 'hkuds game anything'
