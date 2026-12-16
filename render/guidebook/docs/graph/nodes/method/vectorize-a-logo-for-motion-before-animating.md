# Vectorize a logo for motion before animating it

Method · `method:vectorize-a-logo-for-motion-before-animating`

Fit a raster logo with the fewest smooth semantic parts that pass an edge-smoothness gate and high overlap, then choreograph those parts from a written motion brief and land exactly on the verified static vector.

- Source: https://github.com/nolangz/pixel2motion/blob/e9faedb28930df0da2acf17da00c80730a78cfe8/SKILL.md
- First published 2026-06-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/nolangz/pixel2motion)
- Also called: disney principles, final frame contract, logo animation, logo vectorize, raster to svg
- 'disney principles' also names, in rank order: `repo:dylantarre/animation-principles`, `method:map-the-twelve-animation-principles-to-a-context-with-numeric-ranges`
- 'logo animation' also names, in rank order: `skill:render-box-title-and-logo-sting`, `method:vectorize-a-raster-logo-by-complexity-ladder-then-animate-to-its-final-frame`

## When to use

Asked to animate a logo that exists only as PNG, JPG or a screenshot.

## Decide

Smoothness is the hard gate; overlap (IoU) is maximised without a fixed threshold; timing comes from brand personality words and usage context.

## Inputs

Raster logo, brand context, usage (splash, header, loader, hover).

## Method

Analyse the raster and name semantic parts; write the motion brief (three personality words, usage, choreography sketch); fit minimal smooth geometry and keep overlay strips; build the HTML animation with replay and speed controls; probe easing and sweep ink continuity across frames; check the last frame equals the static SVG.

## Expected artifact

logo.svg, logo_motion.html, motion_spec.md, QA strips.

## Check

Edge smoothness passes; final frame matches the static vector; easing probe and ink-delta sweep show no jumps.

## Failure clue

Hundreds of stair-step traced points that cannot be choreographed.

## Provenance

nolangz/pixel2motion SKILL.md

## Links

- part of [Pixel2Motion](../repo/nolangz--pixel2motion.md) (`repo:nolangz/pixel2motion`): method:vectorize-a-logo-for-motion-before-animating provenance names 'nolangz pixel2motion'
- verifies [HTML](../format/html.md) (`format:html`): method:vectorize-a-logo-for-motion-before-animating method names 'html'
- verifies [SVG](../format/svg.md) (`format:svg`): method:vectorize-a-logo-for-motion-before-animating method names 'svg'

## Linked from

- [Logo edge smoothness and overlap check](../verifier/logo-edge-smoothness-and-overlap.md) (`verifier:logo-edge-smoothness-and-overlap`) verifies this
