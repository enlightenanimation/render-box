# Example: a ProcTHOR kitchen, native house JSON and MuJoCo equivalent, with the task 'apple in the fridge'

Source read: `procthor/generation/room_specs.py`, the file lists of `procthor/generation/` and `procthor/databases/`, `ai2thor/controller.py` and `unity/Assets/Scripts/ProceduralTools.cs` by path (allenai/procthor, allenai/ai2thor, Apache-2.0); `env/house.json` follows `HouseDict` in `procthor/utils/types.py` (read); its `metadata` block and the asset ids are unverified. Written, not run.

## Calls, in order (operations that exist today)

1. `sandbox.run`: the house generator script (room polygon, wall list, placement of fridge and counter against walls, apple on a receptacle) writes `env/house.json` and, from the same data, `env/scene.xml`; a JSON Schema lint of the house file.
2. `sandbox.run`: write `env/robot_stretch.xml` from a Menagerie Stretch MJCF passed as an input (the image carries robosuite arms only).
3. `cad.build` for each real fixture or container when wanted, then `mesh.collision`; this example uses box primitives.
4. `world_create` with `env/*`, `ale/task.json`, `ale/instruction.md`, `hidden/*`, `solution/solve.sh`.
5. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, speed], frames: 4, cameras: [overview]}`: the home is stable and looks right.
6. `sandbox.run`: sample `env/reset.json`, reject penetrating draws, settle, keep 50 states as `hidden/episodes.json`; check success is false on all.
7. `physics.control` session: reset to row 0, a few steps, `frames: true` from the robot's head camera.
8. `sandbox.run`: oracle policy scored by `hidden/verify.py` (empty 0, oracle 1); `world_export`, `render ale export`, `render ale lint`.

## Covers

One room in both forms from one description: THOR can load the JSON (native, with THOR's own assets), MuJoCo runs the XML (equivalent). Openness as a hinge angle, containment as a region, and the goal THOR-based suites test (parentReceptacles and isOpen).

## Leaves out

No Unity run exists in Render Box, so the native file is linted, not loaded. THOR's discrete actions (teleporting pickup, magic put) are not modelled: the robot must really open the door. Cooked, sliced, dirty and filled flags, multi-room plans with doors, and ProcTHOR's sampling of room specs and asset groups (one fixed layout here).
