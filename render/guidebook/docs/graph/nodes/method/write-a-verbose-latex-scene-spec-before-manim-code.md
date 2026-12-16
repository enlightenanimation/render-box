# Write a verbose LaTeX scene spec before Manim code

Method · `method:write-a-verbose-latex-scene-spec-before-manim-code`

Turn the ordered concept plan into a long, sequential scene specification with exact LaTeX, colours, positions, timings and transitions per scene, then have the code model implement that spec as one Manim scene class with a scene method per section.

- Source: https://github.com/HarleyCoops/Math-To-Manim/blob/67c3b4e32994394b131af787bf2c7e4f41631d92/legacy/Math-To-Manim/.claude/plugins/math-to-manim/skills/math-to-manim/references/verbose-prompt-format.md
- First published 2025-01-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/HarleyCoops/Math-To-Manim)
- Also called: latex rich prompt, manim prompt template, scene specification, verbose prompt

## When to use

A model is about to write Manim code for a mathematical idea.

## Decide

Specify everything the code would otherwise guess: notation, colour per object, placement, order and durations.

## Inputs

Ordered concepts with equations and visual specs.

## Method

Write an overview (concept count, progression, estimated duration) and requirements (Manim CE, raw-string LaTeX, MathTex for equations, Text for labels, consistent palette). For each concept write a numbered scene: what appears, exact LaTeX, colour, position, animation verbs, timing, transition. Generate code as one Scene/ThreeDScene class whose construct calls one method per scene with a shared palette; clean up mobjects between scenes.

## Expected artifact

Manim script that renders end to end at low quality first.

## Check

Render at -ql; check every LaTeX string compiles and no two text blocks overlap in extracted frames.

## Failure clue

Equations overlapping, leftover mobjects from earlier scenes, LaTeX not in raw strings.

## Provenance

https://github.com/HarleyCoops/Math-To-Manim/blob/67c3b4e32994394b131af787bf2c7e4f41631d92/legacy/Math-To-Manim/.claude/plugins/math-to-manim/skills/math-to-manim/references/verbose-prompt-format.md

## Links

- part of [Math-To-Manim](../repo/harleycoops--math-to-manim.md) (`repo:harleycoops/math-to-manim`): method:write-a-verbose-latex-scene-spec-before-manim-code provenance names 'harleycoops math to manim'
- uses [manim.render](../op/manim.render.md) (`op:manim.render`): read in harleycoops/math-to-manim at 67c3b4e32994: archive/AGENTS.md names 'manim', which op:manim.render runs (tool:manim)
- uses [manim](../tool/manim.md) (`tool:manim`): method:write-a-verbose-latex-scene-spec-before-manim-code summary names 'manim'

## Linked from

- [Weighted rubric eval of explainer scene specs](../verifier/weighted-rubric-eval-of-explainer-scene-specs.md) (`verifier:weighted-rubric-eval-of-explainer-scene-specs`) verifies this
