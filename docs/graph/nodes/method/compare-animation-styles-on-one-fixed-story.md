# Compare animation styles on one fixed story

Method · `method:compare-animation-styles-on-one-fixed-story`

Redraw one short fixed story in many code-drawn styles (SVG filters or canvas, no generative model) so styles can be compared side by side, and reuse a shared shapes file for each new idea.

- Source: https://github.com/deenukhan/animation-styles/blob/7f7afbd4c5a216135e51be354cb245dcfabedb3a/SKILL.md
- First published 2026-11-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/deenukhan/animation-styles)
- Also called: animation styles, code drawn animation, remotion styles, whiteboard style
- 'animation styles' also names, in rank order: `repo:deenukhan/animation-styles`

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

- part of [animation-styles](../repo/deenukhan--animation-styles.md) (`repo:deenukhan/animation-styles`): method:compare-animation-styles-on-one-fixed-story provenance names 'deenukhan animation styles'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): read in deenukhan/animation-styles at 7f7afbd4c5a2: README.md names 'remotion'
- verifies [MP4](../format/mp4.md) (`format:mp4`): method:compare-animation-styles-on-one-fixed-story expected_artifact names 'mp4'
