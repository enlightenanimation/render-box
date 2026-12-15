# Infographic and diagram: smallest source-only world (written, not run)

The world is every file here except this README: `index.html`, `src/look.md`, `src/timeline.js`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `web.snapshot` (`at` 0): the picture.
2. `measure.layout` with a layout file of the text boxes (`min_font_px` 28, `min_contrast` 4.5).
3. `web.pdf` when a print copy is wanted.
4. `measure.visual` against the parent after a data edit (`expect` changed).

Acceptance: the tallest bar is 412 and reaches y 360; bar heights are in the ratio of the numbers; all labels pass the layout check; one bar only is coloured.

Unconfirmed: the layout file's shape for `measure.layout`; whether `web.pdf` keeps the 1080 x 1350 page size; the data is invented for the example and the source line says so.
