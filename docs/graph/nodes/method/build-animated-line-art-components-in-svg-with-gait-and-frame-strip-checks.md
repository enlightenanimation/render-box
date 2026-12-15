# Build animated line-art components in SVG with gait and frame-strip checks

Method · `method:build-animated-line-art-components-in-svg-with-gait-and-frame-strip-checks`

Make thin-pen line-art figures and scenes as live SVG from TypeScript: pin the look, build one figure first, move it with gait, spring and keyed poses, then verify with zoomed frame strips and deterministic capture.

- Source: https://github.com/jdhruv14/line-art-animation/blob/f9be468823ce9efa763be038dca1a90077d2404e/skills/line-art-animation/SKILL.md
- First published 2026-11-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/JDhruv14/line-art-animation)
- Also called: SVG walking figure, day night illustration, ink doodle animation, line art animation
- 'line art animation' also names, in rank order: `repo:jdhruv14/line-art-animation`

## When to use

A request for an animated ink, doodle or line-art illustration, character or living scene, possibly exported to video.

## Decide

Never animate figures with free sine waves; use a gait solver for walks, springs or pendulums for hanging parts, and keyed poses for gestures; show one piece before building a set.

## Inputs

Style choice (pen weight, paper, accent colours), reference clip if any, the scene brief.

## Method

Fix pen and proportions; copy the small library; draw each figure in its own unit space and place it; limbs as two open strokes; clothes around the solved skeleton; compose layers with a time-of-day palette; step frames in debug mode; capture headlessly and encode.

## Expected artifact

A self-contained SVG component and optionally an MP4 from deterministic capture.

## Check

Zoomed frame strips of every moving part; feet do not slide; interactions stepped through; 60 fps in a real tab.

## Failure clue

Bobbing sine walks, sliding feet, closed-tube limbs and a whole set built at once that all look alike.

## Provenance

jdhruv14/line-art-animation skills/line-art-animation/SKILL.md, examples/walker, examples/village

## Links

- part of [line-art-animation](../repo/jdhruv14--line-art-animation.md) (`repo:jdhruv14/line-art-animation`): method:build-animated-line-art-components-in-svg-with-gait-and-frame-strip-checks provenance names 'jdhruv14 line art animation'
- uses [SVG](../format/svg.md) (`format:svg`): method:build-animated-line-art-components-in-svg-with-gait-and-frame-strip-checks summary names 'svg'
