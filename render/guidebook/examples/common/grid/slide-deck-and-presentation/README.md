# Slide deck and presentation: smallest source-only world (written, not run)

The world is every file here except this README: `index.html`, `src/look.md`, `src/slides.json`, `src/timeline.js`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `web.snapshot` (`at` 0.5, then 1.5, then 2.5): one picture a slide.
2. `measure.layout` on each (`min_font_px` 28, `safe_margin` 120).
3. `image.sheet` (`columns` 3) of the three: the deck at a glance.
4. `web.pdf` for a handout copy.

Acceptance: three pictures, one slide each; every headline is a full sentence; no slide exceeds the word limit; margins hold.

Unconfirmed: whether `web.pdf` paginates one slide a page (this page shows one slide by time, so the PDF may hold only the first: a print stylesheet that shows all three is the likely fix); the slide-by-seconds convention is this example's, not the op's; `src/slides.json` is not fetched because local `fetch` in the capture browser is unconfirmed.
