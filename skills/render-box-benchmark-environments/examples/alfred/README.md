# Example: ALFRED `pick_heat_then_place_in_recep` with an object-state layer

Source read: `gen/goal_library.py` (head), and by path `env/tasks.py`, `gen/planner/domains/PutTaskExtended_domain.pddl` (askforalfred/alfred, MIT). Written, not run.

## Calls, in order (operations that exist today)

1. `sandbox.run`: write `env/robot_stretch.xml` from a Menagerie Stretch MJCF passed as an input (the image carries robosuite arms only).
2. `cad.build` for each real fixture or container when wanted, then `mesh.collision`; this example uses box primitives.
3. `world_create` with `env/*`, `ale/task.json`, `ale/instruction.md`, `hidden/*`, `solution/solve.sh`.
4. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, speed], frames: 4, cameras: [overview]}`: the home is stable and looks right.
5. `sandbox.run`: sample `env/reset.json`, reject penetrating draws, settle, keep 50 states as `hidden/episodes.json`; check success is false on all.
6. `physics.control` session: reset to row 0, a few steps, `frames: true` from the robot's head camera.
7. `sandbox.run`: oracle policy scored by `hidden/verify.py` (empty 0, oracle 1); `world_export`, `render ale export`, `render ale lint`.

## Covers

One of ALFRED's seven task types with its two goal conditions, and the smallest honest version of an object state: `heated` is a latched flag set by a rule over geometry and joints, kept by the verifier, exactly as AI2-THOR scripts it. Cool (fridge), clean (sink with tap on) and toggled follow the same pattern; sliced needs a mesh swap.

## Leaves out

ALFRED's 13 discrete actions and interaction masks (our robot acts in joint space), its 120 rooms and 84 object types, the expert FF planner, language annotations by people, and the path-length-weighted score. The flag lives in the verifier only: an agent cannot observe 'heated' except by what it did, where THOR reports it in metadata.
