# Stage 3: style frames for motion design (`style-frames`)

`render-studio-look-dev` is the method for a look frame. This page adds what a motion design job needs on top of it.

## What to make

- Two to four frames at the delivery size, built as code from the start (`svg.render` for a drawing, `web.snapshot`
  for a page frame): the opening frame, one busy frame, the end frame. Design the end frame first: it is the frame
  the whole piece lands on.
- One palette and type file (fonts, sizes, colours, with each text colour paired with its background) that every
  later scene reads.
- For each direction, `image.sheet` of its frames side by side for the choice.

## The check

- `measure.layout` on every frame: no overlap (`max_overlap_px2`), margins (`safe_margin`), smallest type
  (`min_font_px`) and contrast (`min_contrast`) as the brief sets.
- The person picks one direction; the others stay as branches of the world.
- A frame that reads as a slide (a block of text on a plain field) is redone (`render-studio-frames-are-film`).

## Usual failures

- Frames designed at one size and cropped for the others; type is re-laid per ratio.
- A frontier still chosen as the look and never rebuilt in code, so later scenes cannot match it.
