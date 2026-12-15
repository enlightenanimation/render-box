---
name: embodiedbench
title: EmbodiedBench
description: 1,128 tasks testing multimodal language models as embodied agents across four environments: EB-ALFRED (AI2-THOR), EB-Habitat, EB-Navigation (AI2-THOR) and EB-Manipulation (CoppeliaSim, from RLBench), in six capability subsets.
aliases: MLLM embodied agents
systems: bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, mapping-localisation-and-navigation
licence: none stated in repo (code); inherits AI2-THOR (Apache), ReplicaCAD+YCB (CC-BY), RLBench/CoppeliaSim (educational licence) (assets); none stated (data)
---
# EmbodiedBench

## What it measures

1,128 tasks testing multimodal language models as embodied agents across four environments: EB-ALFRED (AI2-THOR), EB-Habitat, EB-Navigation (AI2-THOR) and EB-Manipulation (CoppeliaSim, from RLBench), in six capability subsets.

- **Tasks:** 1128
- **Success check:** reuses each host: ALFRED goal conditions (envs/eb_alfred/EBAlfEnv.py), Habitat predicate task (envs/eb_habitat/predicate_task.py, measures.py), RLBench success conditions, distance to target in EB-Navigation
- **Observations:** egocentric RGB + text feedback
- **Actions:** high-level skill ids (EB-ALFRED, EB-Habitat) or low-level steps and 7-DoF gripper poses
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** AI2-THOR + Habitat 2.0 + CoppeliaSim (EB-Manipulation)
- **Scenes:** 4 environments
- **Objects:** inherited
- **Robots:** abstract agent, Fetch, Franka
- **Definition files:** four gym envs under embodiedbench/envs/*; task JSON lists per capability subset (base, common sense, complex instruction, spatial, visual, long horizon)
- **Assets come from:** inherited

- `embodiedbench/envs/eb_alfred/EBAlfEnv.py`: high-level skill ids over ALFRED, success by ALFRED goal conditions.
- `envs/eb_habitat/predicate_task.py`, `measures.py`: Language Rearrangement predicates on Habitat.
- `envs/eb_navigation/EBNavEnv.py`: low-level steps to an object in THOR.
- `envs/eb_manipulation/EBManEnv.py`: 7-DoF discretised gripper poses.
- Each subset is a JSON list of instructions.

No licence stated for the code; hosts as catalogued; CoppeliaSim is licence-gated.

## Build it in Render Box

Verdict: **with small additions**. with small additions (inherits ALFRED and Habitat)

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent tasks**.

It is a wrapper, so it follows its hosts: the ALFRED and Habitat plans give its two high-level halves, a house plus distance check gives navigation, and the manipulation quarter is an equivalent MuJoCo task set (the RLBench plan). The capability subsets are instruction rewrites a model writes.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/embodiedbench/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Run one published model at its published settings on 100 equivalent EB-ALFRED tasks and compare success with the leaderboard figure.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** EmbodiedBench cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/EmbodiedBench/EmbodiedBench
- Paper: https://arxiv.org/abs/2502.09560
- Licence of code: none stated in repo
- Licence of assets: inherits AI2-THOR (Apache), ReplicaCAD+YCB (CC-BY), RLBench/CoppeliaSim (educational licence)
- Licence of data: none stated
- Files read: `embodiedbench/envs/eb_habitat/predicate_task.py`; `embodiedbench/envs/eb_alfred/EBAlfEnv.py`

## Not available yet

- Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules (engine, M; OmniGibson object_states + transition_rules (MIT) as the design to port)
- Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose (engine, M; none ready-made; mink IK in sandbox.run plus kinematic attach)
- Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz (format exporter, L; habitat-sim and habitat-lab (MIT))
- Goal language compiled to a verifier: BDDL/PDDL with quantifiers, temporal order and dependencies (task language, S; bddl (MIT); unified-planning (Apache-2.0))

What it needs, in one line: Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules; Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
31. Equivalent task packs for CoppeliaSim suites (RLBench's 100 tasks with variations and waypoints) on MuJoCo (exporter, effort L)
