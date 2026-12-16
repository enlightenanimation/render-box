# Light wood in a dark room and score it with a headless ablation scorecard

Method · `method:3d-wood-lighting-scorecard`

One warm directional key through a window rakes procedural wood in a dark room; everything renders to a half-float MSAA target, tone-mapped once; a headless script scores eight image metrics out of 10, with baseline and per-layer ablation.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-wood-lighting-scorecard/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: ablation, score out of 10, scorecard, wood lighting
- 'score out of 10' also names, in rank order: `method:game-dev-combat-skill-polish`, `method:score-against-an-anchored-rubric-and-improve-to-a-target`

## When to use

Wood reads flat, plastic or washed out, or someone asks to get a render to a target score.

## Decide

Measure each quality on the finished frame with frozen time; keep a layer only if ablating it lowers the score.

## Inputs

three.js scene with wood, window key, shafts, dust; scorecard script.

## Method

Render all layers into a HalfFloat MSAA target with no tone mapping; tone-map once in a final pass with dither; tune key, normalBias and band fading by footprint; freeze time, capture headless at fixed size and DPR; score baseline with all layers off, then all on, then ablate each layer; iterate until each item reaches target.

## Expected artifact

Lit scene plus a scorecard JSON with baseline, all-on, ablation and cost.

## Check

Scorecard total reaches target (e.g. 8); every layer's ablation lowers the total; banding run metric below threshold.

## Failure clue

Metric changes when camera sways (time not frozen), grain lost under bright ambient, shadow acne or peter-panning, dark-wall banding.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-wood-lighting-scorecard/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-wood-lighting-scorecard provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:3d-wood-lighting-scorecard inputs names 'three'

## Linked from

- [Headless render scorecard with baseline and per-layer ablation](../verifier/headless-render-scorecard-with-layer-ablation.md) (`verifier:headless-render-scorecard-with-layer-ablation`) verifies this
