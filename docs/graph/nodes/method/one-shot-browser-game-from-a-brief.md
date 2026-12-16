# Build a playable browser game from a one-page brief, then change or grow it

Method · `method:one-shot-browser-game-from-a-brief`

Ask a few questions, write a one-page brief, build a single-folder HTML game with vendored libraries and a provenance record, run the small check, hand it over, then apply post-play changes or grow it into a full web project.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/skills/prototype/SKILL.md
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: /prototype, one-shot game, vibe-coded game workflow
- 'prototype' also names, in rank order: `method:compare-throwaway-fixture-driven-prototype-variants-side-by-side`

## When to use

Someone wants a playable game idea quickly, or wants to change a game an agent already made.

## Decide

Stay in one HTML folder (no build step) until the person asks to grow it; tuning values live in one config file.

## Inputs

The person’s words, pasted reference images, matched genre sheets, optional existing game (door-in).

## Method

1. Ask the card questions and write the brief (look, view, first minute, features, out of scope). 2. Scaffold the folder (index.html, config.js, vendor/, assets/provenance.yaml, evidence/). 3. Build the first minute. 4. Run the small check and fix once. 5. Hand over with a share build. 6. After play: one change round, or grow into a Vite/TypeScript project with tests.

## Expected artifact

A double-clickable game folder, its brief, evidence screenshots and a feel log.

## Check

verifier:one-shot-small-check rows all pass or are named not assessed.

## Failure clue

The game opens blank from disk: a library was fetched from a CDN instead of vendored.

## Provenance

donchitos/claude-code-game-studios .claude/skills/prototype/ and .claude/scripts/one-shot-*.sh

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:one-shot-browser-game-from-a-brief provenance names 'donchitos claude code game studios'
- uses [Seed a game brief from per-genre default sheets](genre-chipset-defaults-for-game-briefs.md) (`method:genre-chipset-defaults-for-game-briefs`): read in donchitos/claude-code-game-studios at abc0de79d6ce: .claude/docs/templates/game-brief.md
- uses [Play a browser game headless with fixed time, seed and an input log](seeded-scripted-headless-run-of-a-browser-game.md) (`method:seeded-scripted-headless-run-of-a-browser-game`): read in donchitos/claude-code-game-studios at abc0de79d6ce: .claude/docs/templates/game-brief.md
- uses [three](../tool/three.md) (`tool:three`): read in donchitos/claude-code-game-studios at abc0de79d6ce: .claude/docs/templates/game-brief.md names 'three'

## Linked from

- [Build a playable game from visual references with evidence](build-a-playable-game-from-visual-references-with-evidence.md) (`method:build-a-playable-game-from-visual-references-with-evidence`) alternative to this
- [One-shot game small check](../verifier/one-shot-small-check.md) (`verifier:one-shot-small-check`) verifies this
- [Stage gate check with PASS / CONCERNS / NOT ASSESSED / FAIL](../verifier/stage-gate-check-with-not-assessed.md) (`verifier:stage-gate-check-with-not-assessed`) verifies this
