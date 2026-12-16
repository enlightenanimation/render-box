# Motion graphics: first test (written, not run)

Runs with `web.capture` (`fps` 30, `seconds` 2) on `index.html`.

The three checks:
1. `measure.cuts` finds no hard cut at 1.0 s, because the accent circle grows into the second scene's ground.
2. `media.probe` reads 60 frames.
3. `measure.visual` between frame 0 and frame 59 is above 0.2: the scene really changed.

Unconfirmed: the method names under `window.__timelines["main"]`; whether `measure.cuts` treats a 250 ms full-frame colour change as a cut (if it does, lengthen the grow to 400 ms).
