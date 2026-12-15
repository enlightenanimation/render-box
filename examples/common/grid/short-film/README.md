# Short film: smallest source-only world (written, not run)

The world is every file here except this README: `src/look.md`, `src/scene.json`, `src/shots.md`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `previs.render` (`scene` src/scene.json, `tier` clay, `render` keys): the storyboard, one or more pictures a shot.
2. `image.sheet` of the keys in shot order: the animatic read without motion.
3. `previs.render` with `render` all at `tier` clay: the moving animatic. Judge timing here, not earlier.
4. Branch the world for the `gone` shot's set change, since a set piece cannot hide by frame.

Acceptance: a viewer shown only the sheet can retell the three beats; no shot is shorter than 2 seconds; the cut from `cross` to `find` lands while the figure still moves.

Unconfirmed: which frames `render` keys picks for a shot; the proxy figure's proportions; how `tier` clay shades an emissive piece; whether `measure.layout` reads a previs frame. Whether a set piece can be hidden for one shot (assumed not: `src/shots.md` says how to branch).
