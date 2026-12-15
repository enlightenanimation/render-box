# Example: BEHAVIOR-1K `bag_groceries` as a Render Box environment package

Source read: `bddl3/bddl/activity_definitions/bag_groceries/problem0.bddl`, `OmniGibson/omnigibson/tasks/behavior_task.py`, `OmniGibson/omnigibson/object_states/inside.py` (path listed, body not read) (StanfordVL/BEHAVIOR-1K, MIT code). Written, not run.

## Calls, in order (operations that exist today)

1. `sandbox.run`: write `env/robot_stretch.xml` from a Menagerie Stretch MJCF passed as an input (the image carries robosuite arms only).
2. `cad.build` for each real fixture or container when wanted, then `mesh.collision`; this example uses box primitives.
3. `world_create` with `env/*`, `ale/task.json`, `ale/instruction.md`, `hidden/*`, `solution/solve.sh`.
4. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, speed], frames: 4, cameras: [overview]}`: the home is stable and looks right.
5. `sandbox.run`: sample `env/reset.json`, reject penetrating draws, settle, keep 50 states as `hidden/episodes.json`; check success is false on all.
6. `physics.control` session: reset to row 0, a few steps, `frames: true` from the robot's head camera.
7. `sandbox.run`: oracle policy scored by `hidden/verify.py` (empty 0, oracle 1); `world_export`, `render ale export`, `render ale lint`.

## Covers

The activity's objects by synset, its `:init` as a reset sampler (everything on the checkout), its `:goal` with the existential over sacks, and partial credit by clause. `Inside` is grounded as the object's origin within the sack's interior box.

## Leaves out

OmniGibson's `Inside` uses ray casts on the container mesh, not a box (differences at the rim). The grocery-store scene, the R1 Pro robot and its 23-DoF action, soft sacks (ours are rigid tubs), and every state BEHAVIOR tracks beyond pose. Activities with `filled`, `covered`, `cooked` or `saturated` cannot be written this way: no liquid, powder or heat exists in the scene.
