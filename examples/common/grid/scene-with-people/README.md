# Scene with people: smallest source-only world (written, not run)

The world is every file here except this README: `src/look.md`, `src/scene.json`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `previs.render` (`scene` src/scene.json, `tier` clay, `render` keys): three key pictures and the blocking report.
2. Read the report for axis and eyeline findings before looking at pictures.
3. `image.sheet` of the keys: cut the three in order and check screen direction.
4. Only then replace a proxy: `human.build` with a cast file, and name its `.blend` as that figure's `figure`.

Acceptance: the report names no axis crossing; ana looks screen right and ben screen left in every picture; both heads clear the frame top.

Unconfirmed: which frames `render` keys picks for a shot; the proxy figure's proportions; how `tier` clay shades an emissive piece; whether `measure.layout` reads a previs frame. Which way `facing_deg` 0 points (taken as +x here); the report's field names.
