# Show text front-on before turning it into 3D

Method · `method:show-text-front-on-before-turning-it-into-3d`

In 3D explainers, every equation or important text first appears as a large camera-parallel card (60-80% of frame width, dark translucent panel) and is read straight-on for several seconds; only then may it anchor into the scene at an angle.

- Source: https://github.com/HarleyCoops/Math-To-Manim/blob/67c3b4e32994394b131af787bf2c7e4f41631d92/archive/codex-pipeline/prompts/nsf_scify/04_judge_geometry.txt
- First published 2025-01-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/HarleyCoops/Math-To-Manim)
- Also called: camera parallel equations, front facing card, readable 3d text

## When to use

A rendered 3D explainer had tilted, tiny or unreadable text.

## Decide

Read first, then place: full-screen read, then anchor in 3D; if the content is mostly text, use a 2D moving-camera scene instead of 3D.

## Inputs

Scene plan with equations and labels.

## Method

For each major formula: cut or zoom to a front-facing card, hold at least about 3 s, then move it into the 3D layout or fade; never introduce readable text at an oblique angle; set a minimum duration and beat count so the explanation is not a placeholder.

## Expected artifact

An explainer whose every equation was readable at least once.

## Check

Sample frames at each equation first appearance; text height and angle relative to camera within limits.

## Failure clue

Equations first seen in perspective; text smaller than a legible fraction of the frame.

## Provenance

https://github.com/HarleyCoops/Math-To-Manim/blob/67c3b4e32994394b131af787bf2c7e4f41631d92/archive/codex-pipeline/prompts/nsf_scify/04_judge_geometry.txt

## Links

- part of [Math-To-Manim](../repo/harleycoops--math-to-manim.md) (`repo:harleycoops/math-to-manim`): method:show-text-front-on-before-turning-it-into-3d provenance names 'harleycoops math to manim'
- uses [manim](../tool/manim.md) (`tool:manim`): method:show-text-front-on-before-turning-it-into-3d provenance names 'manim'
