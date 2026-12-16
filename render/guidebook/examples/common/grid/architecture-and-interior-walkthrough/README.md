# Architecture and interior walkthrough: smallest source-only world (written, not run)

The world is every file here except this README: `src/look.md`, `src/scene.json`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `previs.render` (`scene` src/scene.json, `tier` clay, `render` keys): key pictures of both shots and the blocking report.
2. `image.sheet` of the key pictures: read the path as a strip before changing anything.
3. Change sizes and positions in `src/scene.json` only; rebuild; compare the child's sheet with the parent's.
4. When the path holds, `previs.render` again with `tier` lit for the light study.

Acceptance: both shots render; no key breaks the three checks; the window is the brightest area of every `turn` frame.

Unconfirmed: which frames `render` keys picks for a shot; the proxy figure's proportions; how `tier` clay shades an emissive piece; whether `measure.layout` reads a previs frame.
