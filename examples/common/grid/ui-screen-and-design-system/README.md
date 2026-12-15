# UI screen and design system: smallest source-only world (written, not run)

The world is every file here except this README: `index.html`, `src/look.md`, `src/timeline.js`, `src/tokens.css`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `web.snapshot` (`at` 0): the screen.
2. `measure.layout` with a layout file of the rows and the button (`min_font_px` 17, `min_contrast` 4.5, `safe_margin` 16).
3. Change a token in `src/tokens.css`, never a value in the page; rebuild; `measure.visual` against the parent (`expect` changed).
4. A second screen is a second world branched from this one, sharing `src/tokens.css`.

Acceptance: every row and the button are at least 44 px tall; no literal colour or size appears in the page's rules; the layout check passes.

Unconfirmed: that the snapshot is taken at the stage's 390 x 844 (the op has only `at`); whether a linked stylesheet in `src/` loads in the capture browser; `system-ui` resolves to whatever font the worker has, so pin a font in `assets/` for a real system.
