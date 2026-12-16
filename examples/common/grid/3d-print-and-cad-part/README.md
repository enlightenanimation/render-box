# 3D print and CAD part: smallest source-only world (written, not run)

The world is every file here except this README: `src/bracket.py`, `src/look.md`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `cad.build` with the recipe's parameters: STEP, STL, a preview, facts and metrics; the call fails if volume, size or solid count is off.
2. `model.preview` on the STL for `view` iso, front, side and top.
3. `image.sheet` of the four pictures.
4. Change one named number in `src/bracket.py`, update the expected volume in the recipe, rebuild and compare with the parent.

Acceptance: the three numeric checks pass; both holes go through the base in the top view; the part sits flat on z 0 with no overhang above 45 degrees except the hole roofs (none here: holes are vertical).

Unconfirmed: the unit of `volume` (taken as mm3); whether `size` is compared in x, y, z order; print clearances (a 6 mm bolt usually wants a 6.4 mm hole) are a design choice this file leaves at nominal.
