# Build a playable game from visual references with evidence

Method · `method:build-a-playable-game-from-visual-references-with-evidence`

Turn images, videos or sketches into a playable game: inspect the actual media, separate observation from inference, build one polished scene matching style, compare to the reference, then expand.

- Source: https://github.com/gokayfem/reference-to-game/blob/6a00e491f578bbfcbdba45f0c7bddf4693016e61/skills/reference-to-game/SKILL.md
- First published 2026-11-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/gokayfem/reference-to-game)
- Also called: image to game, reference to game, style-matched game
- 'reference to game' also names, in rank order: `repo:gokayfem/reference-to-game`

## When to use

A user supplies references and wants a game that looks like them.

## Decide

Style and colour relationships first; choose 2D, 2.5D or 3D by what best preserves the input; design missing rules explicitly.

## Inputs

Reference files, brief, chosen engine (Three.js by default).

## Method

Open and inspect each reference; record what governs appearance, identity, mechanics and UI; build one scene with a real action and HUD; capture it beside the reference and fix the largest mismatches; implement a full loop with input, feedback, goal and restart; keep rules separate from rendering with tests.

## Expected artifact

A playable build, reference comparison captures and gameplay evidence.

## Check

Side-by-side reference comparisons; rules tests pass; recorded real gameplay.

## Failure clue

Default low-poly look imposed; mechanics copied from generated-video artefacts; claims without inspected files.

## Provenance

gokayfem/reference-to-game skills/reference-to-game/SKILL.md, prompts/reference-to-game.md, examples/

## Links

- alternative to [Build a playable browser game from a one-page brief, then change or grow it](one-shot-browser-game-from-a-brief.md) (`method:one-shot-browser-game-from-a-brief`): adds evidence-first reference matching and comparison captures
- part of [reference-to-game](../repo/gokayfem--reference-to-game.md) (`repo:gokayfem/reference-to-game`): method:build-a-playable-game-from-visual-references-with-evidence provenance names 'gokayfem reference to game'
- requires [three](../tool/three.md) (`tool:three`): method:build-a-playable-game-from-visual-references-with-evidence inputs names 'three'
