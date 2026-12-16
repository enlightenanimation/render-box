# Character showcase and turnaround: smallest source-only world (written, not run)

The world is every file here except this README: `src/look.md`, `src/scene.json`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `human.build` with a cast file when the character exists; until then the proxy stands in.
2. `previs.render` (`scene` src/scene.json, `tier` lit, `render` all): eight one-frame shots, one a view.
3. `image.sheet` (`columns` 8) of the eight frames: the turnaround strip.
4. `measure.visual` between this strip and the parent's (`expect` changed after a design edit, same after a light-only edit to the scene's world).

Acceptance: eight frames; the figure's height in pixels differs by under 2% between views; the strip reads as one rotation with no jump.

Unconfirmed: which frames `render` keys picks for a shot; the proxy figure's proportions; how `tier` clay shades an emissive piece; whether `measure.layout` reads a previs frame. That a one-frame shot is allowed to render (`frame_in` equal to `frame_out` passes the validator).
