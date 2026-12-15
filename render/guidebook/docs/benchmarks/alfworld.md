---
name: alfworld
title: ALFWorld
description: ALFRED's tasks as TextWorld games aligned with the visual simulator: 6 task types, 3,553 training games; a standard test for language-model agents.
aliases: 
systems: bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); Apache-2.0 (AI2-THOR) (assets); MIT (data)
---
# ALFWorld

## What it measures

ALFRED's tasks as TextWorld games aligned with the visual simulator: 6 task types, 3,553 training games; a standard test for language-model agents.

- **Tasks:** 6
- **Success check:** PDDL goal in each game file checked by TextWorld (alfworld/data/alfred.pddl, alfred.twl2)
- **Observations:** text observations or RGB
- **Actions:** text commands
- **Language instructions:** yes
- **Demonstrations:** 3,553 train games from ALFRED

## Environment

- **Engine:** TextWorld + AI2-THOR
- **Scenes:** 120
- **Objects:** as ALFRED
- **Robots:** abstract agent
- **Definition files:** game.tw-pddl per ALFRED trajectory; alfworld/agents/environment/alfred_tw_env.py and alfred_thor_env.py
- **Assets come from:** hand-made (iTHOR)

- Game: `game.tw-pddl` a trajectory, holding a PDDL problem over `alfworld/data/alfred.pddl` and the text grammar `alfred.twl2`.
- Environment: `alfworld/agents/environment/alfred_tw_env.py` (text) and `alfred_thor_env.py` (visual); success is the PDDL goal in TextWorld.

Code and data MIT.

## Build it in Render Box

Verdict: **with small additions**. with small additions (the game-file writer)

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native files**.

Pure symbolic: a model writes the PDDL problem for a home (receptacles, objects, locations) in `sandbox.run`; the same symbolic state is derived from an MJCF house's object regions, so one home gives both a physical and a text game. No simulator op is needed for the text side.

## Checks

Generate 100 games, solve each with ALFWorld's own handcoded expert and require every game to be winnable; compare step counts with the original distribution.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (3,553 train games from ALFRED), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** ALFWorld cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/alfworld/alfworld
- Paper: https://arxiv.org/abs/2010.03768
- Licence of code: MIT
- Licence of assets: Apache-2.0 (AI2-THOR)
- Licence of data: MIT
- Files read: `alfworld/data/alfred.pddl`; `alfworld/agents/environment/alfred_tw_env.py`

## Not available yet

- Symbolic home exporters: VirtualHome environment graph JSON and TextWorld PDDL game files (format exporter, S; VirtualHome EvolvingGraph (MIT); TextWorld (MIT))
- Goal language compiled to a verifier: BDDL/PDDL with quantifiers, temporal order and dependencies (task language, S; bddl (MIT); unified-planning (Apache-2.0))

What it needs, in one line: Symbolic home exporters: VirtualHome environment graph JSON and TextWorld PDDL game files; Goal language compiled to a verifier: BDDL/PDDL with quantifiers, temporal order and dependencies

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
