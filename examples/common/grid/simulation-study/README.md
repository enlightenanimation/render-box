# Simulation study: smallest source-only world (written, not run)

The world is every file here except this README: `src/drop.xml`, `src/look.md`, `src/question.md`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `physics.run` with the recipe's parameters: 8 rows, 100 samples each, and the measures.
2. `sandbox.run` (`runtime` python) with a short plotting script when a picture of the energy curves is wanted (matplotlib is in the python runtime).
3. Change one value in `src/drop.xml` (for example `timestep` 0.004); rebuild; compare the child's measures with the parent's.
4. `physics.batch` only when the question needs thousands of rows.

Acceptance: all three checks hold for every row; the first bounce apex is below the drop height in every row.

Unconfirmed: the names and layout of the measure outputs; what `qpos_noise` perturbs on a free joint (position, orientation or both); whether energy includes contact potential.
