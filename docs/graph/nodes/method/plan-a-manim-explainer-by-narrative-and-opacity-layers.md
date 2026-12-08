# Plan a Manim explainer by narrative and opacity layers

Method · `method:plan-a-manim-explainer-by-narrative-and-opacity-layers`

Before code, state the misconception corrected and the key moment; show geometry before algebra; layer opacity by role (primary 1.0, context 0.4, structure 0.15); pause after reveals; share one palette and timing across scenes.

- Source: https://github.com/browser-use/video-use
- Also called: 3blue1brown style, manim pipeline, math animation

## When to use

Producing a 3Blue1Brown-style math or algorithm animation with Manim CE.

## Decide

Pick a mode (concept explainer, equation derivation, algorithm, data story) and its reference before scene code.

## Inputs

Topic, Manim CE, LaTeX, ffmpeg.

## Method

Write the narrative arc; plan scenes; build with consistent palette and sizes; apply opacity layering; add waits after each animation; render and review for clutter.

## Expected artifact

Rendered Manim scenes joined into one video.

## Check

Review frames for clutter, timing and slide-like look before delivery.

## Failure clue

Everything at full brightness; rushed transitions; random colours per scene.

## Provenance

https://github.com/browser-use/video-use (skills/manim-video/SKILL.md)

## Links

- alternative to [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`): adds pedagogy and visual-hierarchy rules; render-box-manim covers running Manim on Render Box
- part of [video-use](../repo/browser-use--video-use.md) (`repo:browser-use/video-use`)
- requires [manim](../tool/manim.md) (`tool:manim`)

## Linked from

- [Generate a teaching Manim animation with collision check and frame review](generate-a-teaching-manim-animation-with-collision-check-and-frame-review.md) (`method:generate-a-teaching-manim-animation-with-collision-check-and-frame-review`) alternative to this
