# Environment and diorama: smallest source-only world (written, not run)

The world is every file here except this README: `src/look.md`, `src/scene.json`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `previs.render` (`scene` src/scene.json, `tier` clay, `render` keys): five key pictures along the orbit.
2. `image.sheet` of them: squint test for the three value groups.
3. Edit `src/scene.json`; rebuild; compare with the parent.
4. `previs.render` with `tier` lit once the clay read holds.

Acceptance: the hut is found first in each key picture; the three layers stay separate; nothing floats or intersects the camera path.

Unconfirmed: which frames `render` keys picks for a shot; the proxy figure's proportions; how `tier` clay shades an emissive piece; whether `measure.layout` reads a previs frame.
