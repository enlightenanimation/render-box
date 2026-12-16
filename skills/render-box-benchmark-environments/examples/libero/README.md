# Example: LIBERO-Goal "open the middle drawer of the cabinet" as a Render Box environment package

Source read: `bddl_files/libero_goal/open_the_middle_drawer_of_the_cabinet.bddl`, `envs/bddl_base_domain.py`,
`envs/predicates/__init__.py`, `envs/env_wrapper.py`, `envs/objects/articulated_objects.py` (`WoodenCabinet`),
`envs/problems/libero_tabletop_manipulation.py` (Lifelong-Robot-Learning/LIBERO, MIT code). Written, not run.

## Calls, in order (operations that exist today)

1. `cad.build` for each cabinet part when a real cabinet is wanted (carcass, three trays, handles; `size` and
   `solids` checked), then `mesh.collision {scale: 0.001}` a part; paste each `collision.xml`'s asset and geom
   lines into `scene.xml` under the matching body. This example skips it and uses boxes.
2. `sandbox.run {runtime: bash}`: a script on `/opt/tools/gfx/bin/python` reads the Panda and PandaGripper MJCF
   from the image's robosuite assets and writes `env/robot_panda.xml` with the base at the table edge.
3. `world_create` with `env/*`, `ale/task.json`, `ale/instruction.md` (the two instructions and "write
   `/home/user/submission/policy.py`"), `hidden/success.json`, `hidden/verify.py`, `solution/solve.sh`.
4. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, limits, speed], frames: 4,
   cameras: [agentview]}`: nothing explodes, drawers stay shut under gravity, the picture matches the task.
5. `sandbox.run`: sample `reset.json` (seed 0), reject penetrating draws, step `settle_steps`, keep 50 stable
   states as `hidden/episodes.json` (`states` [50, nq + nv]); check success is false on all 50.
6. `physics.control` session on `scene.xml`: `reset`, `qpos`/`qvel` from row 0, torque `ctrl` for a few steps,
   `frames: true`: the observation keys and the agentview picture a policy would get.
7. `sandbox.run`: the oracle `solution/policy.py` (reach the middle handle, close, pull 0.16 m along the drawer
   axis) scored by `hidden/verify.py`: empty submission 0, oracle 1.
8. Hidden instances `i0..i3` as forks that change files: another cabinet yaw, a heavier drawer
   (`physics.fit`-style damping), distractors swapped. `world_export`, `render ale export`, `render ale lint`.

## Covers

The task's objects, fixture and named regions; the BDDL's placement ranges and cabinet yaw; the goal `Open` with
the suite's own threshold (drawer joint below −0.14 m); table size and height; controller gains and limits;
20 Hz control; 50 frozen evaluation states; two camera names at 128×128.

## Leaves out

The original meshes and textures (LIBERO's scanned objects carry their own licences; these are stand-ins); the
other fixtures in this scene (stove, wine rack: add as bodies the same way); the full `OSC_POSE` (orientation
control and robosuite's exact torque law; the verifier's controller is position-only and marked); the wrist
camera's pose; LIBERO's 50 human demonstrations; loading by LIBERO's own code (a native exporter would do that: this package's `task.json`, `reset.json` and `success.json` map onto its BDDL line for line).

## What this taught the package form

- A predicate atom on an articulated object needs its **threshold in `objects.json`** (`articulation.open_below`),
  because LIBERO keeps it in the object class; `success.json` then only names the object and joint.
- Regions must be **named sites in the MJCF** so `on`/`in` atoms and BDDL export share one name.
- `reset.json` variables need `on: <surface>` (height comes from the surface) and a fixed-yaw form.
- A policy benchmark's submission is code, not files: the verifier owns simulator, controller and predicate, and
  the export skill's "empty submission 0, oracle 1" proof still holds.
- Without a rollout operation and a controller layer the verifier re-implements both (60 of its 75 lines). A rollout operation and a controller layer would remove that cost.
