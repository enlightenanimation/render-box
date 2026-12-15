# Flat vector: first test (written, not run)

Runs with `web.capture` (`fps` 30, `seconds` 2) on `index.html`.

The three checks:
1. `media.probe` reads 60 frames at 512 by 512.
2. `measure.visual` between two captures of the same page is 0 on frames 0, 30 and 59: the page seeks, it does not play.
3. `measure.layout` on a `web.snapshot` at 1.9 s finds the square within 2 px of x 176, y 176, 160 wide.

Unconfirmed: the method names under `window.__timelines["main"]` (marked in the file). The Web Animations calls are standard.
