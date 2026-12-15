# Example: a VirtualHome activity as graph, program and goal

Source read: the file lists of `virtualhome/simulation/evolving_graph/` and `virtualhome/resources/` (xavierpuigf/virtualhome, MIT);
the executor's body was not opened, so the precondition rules in `hidden/verify.py` are a reduced, unverified set. Written, not run.

## Calls, in order (operations that exist today)

1. Build the home as MJCF in a world, with `room_*`, `*_top` and `*_inside` region sites (see the `ai2-thor` example).
2. `physics.run` on the home: stable, nothing interpenetrating.
3. `sandbox.run`: `env/derive_graph.py scene.xml properties_data.json graph.json` turns geometry into the environment graph.
4. A model writes `ale/instruction.md`, `hidden/goal.json` and the oracle `solution/program.txt` (shown as `env/program.txt`).
5. `sandbox.run`: `hidden/verify.py` on an empty submission (0) and on the oracle (1).
6. `world_export`, `render ale export`, `render ale lint`. Pictures of the activity: `blender.render` of the same home with a `human.build` figure.

## Covers

VirtualHome's three files: the environment graph (nodes with states and properties, edges ON and INSIDE), the program in its
script syntax, and a goal as graph predicates. The agent submits a program, which is how language-model planners are scored on it.

## Leaves out

The Unity renderer and animated avatars, most of the 12+ actions and their preconditions, CLOSE and FACING edges, the 7 apartments
and about 350 object classes, and Watch-And-Help's two-agent setting. For exact scoring use the suite's own EvolvingGraph in a runtime image.

## Package form

A symbolic package: `env/env.json` names the engine `symbolic`, `env/graph.json` is the world, the goal is `hidden/success.json` and the oracle program is `solution/program.txt`.
