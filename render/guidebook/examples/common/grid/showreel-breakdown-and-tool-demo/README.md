# Showreel breakdown and tool demo: smallest source-only world (written, not run)

The world is every file here except this README: `index.html`, `src/look.md`, `src/timeline.js`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `web.snapshot` (`at` 1.0, 4.0 and 7.0): each layer full-frame.
2. `measure.visual` between the stills at 1.0 and 4.0 (`expect` changed): the layers differ.
3. `web.capture` (`fps` 30, `seconds` 8).
4. For a real shot, replace each SVG with that pass's picture in `assets/`, all three rendered from one camera at one size.

Acceptance: three full-frame holds of 2 s; the wipe line is the only thing moving; the label changes as the line passes the frame centre.

Unconfirmed: whether `clip-path: inset()` is honoured by the capture browser; whether `<img>` passes from `assets/` load without a server path; label wording is a choice.
