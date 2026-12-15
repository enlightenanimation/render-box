# Vectorise a raster logo by a complexity ladder, then animate to a final-frame contract

Method · `method:vectorize-a-raster-logo-by-complexity-ladder-then-animate-to-its-final-frame`

Fit the logo with the lowest-complexity geometry that passes overlay QA (primitives, composites, then curves), with edge smoothness as a hard gate and IoU maximised, structure it into semantic parts, and choreograph motion that ends exactly on the verified static vector.

- Source: https://github.com/vibe-motion/skills/blob/f558ec411484b7b20893dff0a1d4408dd386044c/pixel2motion/SKILL.md
- First published 2026-03-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/vibe-motion/skills)
- Also called: logo animation, logo reveal, logo vectorization, pixel to svg
- 'logo animation' also names, in rank order: `skill:render-box-title-and-logo-sting`, `method:vectorize-a-logo-for-motion-before-animating`
- 'logo reveal' also names, in rank order: `skill:render-box-title-and-logo-sting`

## When to use

A raster logo must become a clean SVG and a branded animation.

## Decide

Do not maximise pixel fit by default; escalate complexity only when the overlay shows a structural mismatch; the last frame equals the static SVG.

## Inputs

Raster logo, usage context (splash, header, loader, hover), brand words.

## Method

Analyse the raster and name semantic parts; write a motion brief (three personality words, duration by context, reveal pattern); fit geometry up the ladder, saving overlay iterations; gate on edge smoothness, then raise IoU; structure parts as animation actors; choreograph with selected principles and easing tokens; render frames and run motion QA (easing probe, ink continuity sweep); confirm the final frame matches the vector.

## Expected artifact

logo.svg, logo_motion.html, motion_spec.md and QA strips.

## Check

Smoothness gate passes; overlay shows no structural mismatch; final frame pixel-matches the static render.

## Failure clue

Hundreds of stair-step traced points, animation ending off the brand mark.

## Provenance

vibe-motion/skills pixel2motion/SKILL.md

## Links

- part of [Vibe Motion Skills](../repo/vibe-motion--skills.md) (`repo:vibe-motion/skills`): method:vectorize-a-raster-logo-by-complexity-ladder-then-animate-to-its-final-frame provenance names 'vibe motion skills'
- uses [HTML](../format/html.md) (`format:html`): method:vectorize-a-raster-logo-by-complexity-ladder-then-animate-to-its-final-frame expected_artifact names 'html'
- uses [SVG](../format/svg.md) (`format:svg`): method:vectorize-a-raster-logo-by-complexity-ladder-then-animate-to-its-final-frame trigger names 'svg'
- uses [Apply animation principles to procedural motion from event poses](apply-disney-principles-to-procedural-motion-from-event-poses.md) (`method:apply-disney-principles-to-procedural-motion-from-event-poses`): read in vibe-motion/skills at f558ec411484: pixel2motion/SKILL.md names '12 principles'
