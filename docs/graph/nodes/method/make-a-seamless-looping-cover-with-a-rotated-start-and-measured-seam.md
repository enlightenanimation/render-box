# Make a seamless looping cover with a rotated start and measured seam

Method · `method:make-a-seamless-looping-cover-with-a-rotated-start-and-measured-seam`

Animate one named element of a cover as a pure function of time, capture 180 frames at 20 fps, rotate the loop so frame one shows the finished picture, and measure the first-to-last frame difference instead of eyeballing the seam.

- Source: https://github.com/charlie947/motion-graphics-skills/blob/main/skills/loop-cover/SKILL.md
- Also called: looping gif cover, seamless loop

## When to use

A newsletter or blog cover should move subtly in the inbox.

## Decide

One element, one move; still frame must stand alone.

## Inputs

Finished cover (PNG or HTML) at 7:5, the element, the move.

## Method

1) HTML: animate the element with window.seek. Image: mask the element and animate in code. 2) Capture 180 frames. 3) Rotate the sequence so frame 1 is the finished state. 4) Encode GIF. 5) Measure the seam.

## Expected artifact

An 896x640 looping GIF.

## Check

Pixel difference between last and first frame near zero; frame 1 reads as the cover.

## Failure clue

Visible jump at loop; everything moves instead of one element.

## Provenance

charlie947/motion-graphics-skills skills/loop-cover/SKILL.md

## Links

- part of [motion-graphics-skills](../repo/charlie947--motion-graphics-skills.md) (`repo:charlie947/motion-graphics-skills`)
- uses [Render a seekable HTML motion film frame by frame](render-a-seekable-html-motion-film-frame-by-frame.md) (`method:render-a-seekable-html-motion-film-frame-by-frame`)
- verifies [GIF](../format/gif.md) (`format:gif`)
