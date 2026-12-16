# Product ad: smallest source-only world (written, not run)

The world is every file here except this README: `index.html`, `src/look.md`, `src/timeline.js`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `web.snapshot` (`at` 1.0, then 3.0, then 5.5): one still a beat. Fix layout here.
2. `measure.layout` on each still with a layout file listing the text boxes and the safe margins.
3. `web.capture` (`fps` 30, `seconds` 6).
4. `media.verify` on the capture: length, size and frame rate.

Acceptance: the three stills pass layout; the bottle is whole in every frame after 0.5 s; the capture is 6.0 s at 1080 x 1920.

Unconfirmed: the layout file's shape for `measure.layout`; the platform cover zones (220 px and 420 px are common figures, check the target platform); a real product needs its own approved picture in `assets/`, which this world replaces with a drawing.
