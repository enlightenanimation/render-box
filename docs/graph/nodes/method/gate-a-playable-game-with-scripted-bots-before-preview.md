# Gate a playable game with scripted bots before preview

Method · `method:gate-a-playable-game-with-scripted-bots-before-preview`

Build a small original game from a one-sentence promise through a greybox the user plays, a locked look and feature-by-feature build, and gate every preview with scripted bots that check errors, win and lose paths, restart, frame time and softlocks.

- Source: https://github.com/codepawl/creator-generalist/blob/8d0e48ff552a804745e40123d19e9b540df8f40e/plugins/game-generalist/skills/game-generalist/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/codepawl/creator-generalist)
- Also called: game bot qa, greybox prototype, playtest bots

## When to use

An agent is asked to make a game prototype or jam entry on web, Godot, Unity or Unreal.

## Decide

Prototype, game or polish mode decides the steps; engine is a brief slot; never recreate an existing commercial game.

## Inputs

one-sentence promise, target engine, time box

## Method

Write the brief with done condition and cut list. Build a greybox of the core loop and let the user play it; decide go or kill. Lock the look. Build feature by feature. Before any preview, run bots that play to a win, to a loss, restart, measure frame time and detect softlocks; fix and rerun. Write a measured playtest report.

## Expected artifact

a playable build plus a bot playtest report

## Check

bots reach win and lose, restart cleanly, no console errors, frame time under budget, no softlock

## Failure clue

a preview shown before bots ran; a "like X" request copying the original game's assets

## Provenance

codepawl/creator-generalist@8d0e48ff55 plugins/game-generalist/skills/game-generalist/SKILL.md; codepawl/creator-generalist@8d0e48ff55 plugins/game-generalist/skills/game-generalist/tests/

## Links

- part of [creator-generalist](../repo/codepawl--creator-generalist.md) (`repo:codepawl/creator-generalist`): method:gate-a-playable-game-with-scripted-bots-before-preview provenance names 'codepawl creator generalist'
- uses [godot](../tool/godot.md) (`tool:godot`): method:gate-a-playable-game-with-scripted-bots-before-preview trigger names 'godot'
