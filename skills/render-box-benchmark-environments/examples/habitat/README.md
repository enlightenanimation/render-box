# Example: a Habitat one-object rearrangement episode as a package and as native files

Source read: `habitat-lab/habitat/config/habitat/task/rearrange/pddl/tidy_house.yaml`, the file lists of `habitat/datasets/rearrange/` and `habitat/tasks/rearrange/multi_task/` (facebookresearch/habitat-lab, MIT). The episode and scene-instance bodies were not opened: both files under `native/` are unverified. Written, not run.

## Calls, in order (operations that exist today)

1. `sandbox.run`: write `env/robot_stretch.xml` from a Menagerie Stretch MJCF passed as an input (the image carries robosuite arms only).
2. `cad.build` for each real fixture or container when wanted, then `mesh.collision`; this example uses box primitives.
3. `world_create` with `env/*`, `ale/task.json`, `ale/instruction.md`, `hidden/*`, `solution/solve.sh`.
4. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, speed], frames: 4, cameras: [overview]}`: the home is stable and looks right.
5. `sandbox.run`: sample `env/reset.json`, reject penetrating draws, settle, keep 50 states as `hidden/episodes.json`; check success is false on all.
6. `physics.control` session: reset to row 0, a few steps, `frames: true` from the robot's head camera.
7. `sandbox.run`: oracle policy scored by `hidden/verify.py` (empty 0, oracle 1); `world_export`, `render ale export`, `render ale lint`.
8. Native route (needs two things Render Box lacks): Blender exports each body as GLB; a navmesh; then `native/*.json` are written by `sandbox.run` and loaded by habitat-sim (MIT) in a suite runtime image.

## Covers

The episode as Habitat means it: a start object pose drawn on a receptacle, a goal pose on another, a robot start on free floor, success as object within a radius of the goal and released. The same episode in both forms.

## Leaves out

The navmesh (start sampling, geodesic distance, SPL), Habitat's suction grasp, its Fetch robot, the articulated fridge and drawers of ReplicaCAD (`ao_states` empty here), sensors beyond one RGB-D camera, and the composite PDDL tasks with several objects.
