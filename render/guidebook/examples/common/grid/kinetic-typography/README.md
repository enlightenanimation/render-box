# Kinetic typography: first test (written, not run)

Runs with `web.capture` (`fps` 30, `seconds` 2) on `index.html` with `font.woff2` beside it (any variable font from the library with a weight axis of 300 to 900; the file is not included here).

The three checks:
1. `measure.text_match` on the frame at 1.9 s reads "Make it move".
2. `measure.layout` on a `web.snapshot` at 1.9 s finds no clipped or overlapping text.
3. `measure.visual` between 1.4 s and 1.9 s is above zero: the weight changed while the word stayed in place.

Unconfirmed: the timeline method names; whether the capture waits for a timeline registered after `document.fonts.ready`; whether the capture browser animates `font-variation-settings` (this test settles it). The width of "move" grows with weight, so the row may shift a few pixels; a fixed-width box would stop that.
