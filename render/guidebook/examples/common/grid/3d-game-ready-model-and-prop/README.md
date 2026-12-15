# 3D game-ready model and prop: smallest source-only world (written, not run)

The world is every file here except this README: `src/crate.py`, `src/look.md`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `cad.build` (`script` src/crate.py, `size` [800, 800, 800], `size_tolerance` 0.5, `solids` 1): STEP, STL, a preview, facts and metrics.
2. `model.preview` on the STL for `view` iso, front, side and top: the four pictures to judge.
3. `image.sheet` of the four.
4. After the game mesh exists: `measure.mesh_match` (`candidate` the game mesh, `reference` this STL, `align` centre, `min_iou` 0.9).

Acceptance: the size and solid checks pass; the chamfer is visible as a light band on every outer edge in the iso picture; panels read as inset, not as holes.

Unconfirmed: that `chamfer` on all twelve edges of a box succeeds before the cuts in this build123d version; the triangle count of the STL (read it from the metrics before promising a budget); texturing and UVs are not covered by this world.
