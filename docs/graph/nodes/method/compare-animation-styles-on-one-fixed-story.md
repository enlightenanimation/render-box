# Compare animation styles on one fixed story

Method · `method:compare-animation-styles-on-one-fixed-story`

Redraw one short fixed story in many code-drawn styles (SVG filters or canvas, no generative model) so styles can be compared side by side, and reuse a shared shapes file for each new idea.

- Source: https://github.com/deenukhan/animation-styles
- Also called: animation styles, code drawn animation, remotion styles, whiteboard style

## When to use

Choosing or demonstrating a visual style for a short silent animation.

## Decide

Keep the story beats fixed; only the style component changes.

## Inputs

Idea, style name, six story beats.

## Method

Plan the idea on the six beats; put objects as SVG paths in one shapes file in the story's coordinates; build one component per style importing those shapes; render 150 frames at 30 fps.

## Expected artifact

One MP4 per style of the same story.

## Check

All styles hit the same beat times; outputs are repeatable across renders.

## Failure clue

Per-style shape copies drifting apart.

## Provenance

deenukhan/animation-styles SKILL.md

## Links

- part of [animation-styles](../repo/deenukhan--animation-styles.md) (`repo:deenukhan/animation-styles`)
- requires [Remotion](../tool/remotion.md) (`tool:remotion`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
