# Draw pixel art on a fixed logical canvas and integer-scale it

Method · `method:draw-pixel-art-on-a-fixed-logical-canvas-and-integer-scale-it`

Render pixel animation to an offscreen canvas at a fixed small logical resolution with all coordinates snapped to integers, then blit it to the display canvas at the largest integer factor that fits, centred, with smoothing disabled.

- Also called: integer scaling, pixel art canvas

## When to use

A model writes a pixel-art animation in Canvas 2D.

## Decide

Fix the logical resolution (e.g. 128x96) and never draw at sub-pixel positions; scale only by integers.

## Inputs

Logical width and height, sprite drawing code.

## Method

1) Create the offscreen logical canvas. 2) Draw every frame there at integer coordinates. 3) Compute the largest integer scale fitting the window; centre. 4) Disable image smoothing and set CSS pixelated. 5) Blit each frame.

## Expected artifact

A crisp pixel animation in one self-contained HTML file.

## Check

Capture a frame and check every logical pixel maps to an exact square block with no blended edge colours.

## Failure clue

Blurry or uneven pixels from fractional scale; sub-pixel jitter in motion.

## Provenance

joeseesun/opus-video-prompts prompts/17-pixel-wizard.md @7977c807

## Links

- part of [opus-video-prompts](../repo/joeseesun--opus-video-prompts.md) (`repo:joeseesun/opus-video-prompts`)
- uses [HTML](../format/html.md) (`format:html`)
