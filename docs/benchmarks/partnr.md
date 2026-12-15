---
name: partnr
title: PARTNR
description: 100,000 natural-language tasks for a robot and a human partner in 60 HSSD homes with 5,819 objects, in Habitat 3.0; tasks and their evaluation functions are LLM-generated, simulation-filtered and, for 1,000 episodes, human-verified.
aliases: human-robot collaboration planning
systems: bimanual-and-mobile-manipulator, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); HSSD CC-BY-NC-4.0; OVMM objects mixed (Google Scanned Objects CC-BY-4.0, ABO CC-BY-NC, AI2-THOR Apache, HSSD) (assets); CC-BY-NC-4.0 (ai-habitat/partnr_episodes) (data)
---
# PARTNR

## What it measures

100,000 natural-language tasks for a robot and a human partner in 60 HSSD homes with 5,819 objects, in Habitat 3.0; tasks and their evaluation functions are LLM-generated, simulation-filtered and, for 1,000 episodes, human-verified.

- **Tasks:** 100000
- **Success check:** per-episode evaluation: propositions (is_on_top, is_inside, is_in_room, is_next_to, is_clean, is_filled, is_powered_on) + dependencies (after/before/while satisfied) + constraints (temporal order, same/different argument, terminal): habitat_llm/agent/env/evaluation/evaluation_functions.py, predicate_wrappers.py; percent complete and success
- **Observations:** partial scene graph in text, or RGB-D with learned skills
- **Actions:** skill calls (Navigate, Pick, Place, Open, Close, Clean, Fill, Pour, PowerOn) as tool calls
- **Language instructions:** yes
- **Demonstrations:** none; 1,000 human-validated episodes with human baselines

## Environment

- **Engine:** Habitat-Sim 3.0
- **Scenes:** 60
- **Objects:** 5819
- **Robots:** Spot, humanoid avatar
- **Definition files:** episodes .json.gz (Habitat RearrangeEpisode + instruction + evaluation_propositions + constraints); LLM task and evaluation generators in dataset_generation/benchmark_generation/**; object states are kinematic flags in sims/collaboration_sim.py
- **Assets come from:** hand-made (HSSD) + LLM-generated tasks, simulation-filtered, human-verified val/test

- Episode: a Habitat RearrangeEpisode plus instruction, `evaluation_propositions`, dependencies and constraints, in `.json.gz`.
- Check: `habitat_llm/agent/env/evaluation/evaluation_functions.py` (EvaluationProposition, EvaluationPropositionDependency with while/after/before satisfied, constraints for temporal order and same or different arguments) over predicates in `predicate_wrappers.py` (is_on_top, is_inside, is_in_room, is_next_to, is_clean, is_filled, is_powered_on). Metrics: percent complete and success.
- Object states are flags kept in `habitat_llm/sims/collaboration_sim.py`.
- Generation: `dataset_generation/benchmark_generation/**`.

Code MIT; HSSD and the episodes CC-BY-NC-4.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent tasks now; native episodes after the Habitat exporter, in homes that are not HSSD**.

The task and evaluation generation is exactly a model writing a task and its verifier, which Render Box's task folder already separates. 1. Own homes as MJCF with room and receptacle annotations. 2. A model writes instruction plus propositions JSON; a filter run (`physics.run` and a scripted oracle) drops infeasible ones. 3. The verifier is PARTNR's evaluation classes, pure Python, reading our state.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/partnr/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

On 200 generated episodes run PARTNR's oracle-skill planner baseline and require its percent-complete to match the published oracle figure within sampling error; hand-check 50 evaluation functions as the paper did.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** PARTNR cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/facebookresearch/partnr-planner
- Paper: https://arxiv.org/abs/2411.00081
- Licence of code: MIT
- Licence of assets: HSSD CC-BY-NC-4.0; OVMM objects mixed (Google Scanned Objects CC-BY-4.0, ABO CC-BY-NC, AI2-THOR Apache, HSSD)
- Licence of data: CC-BY-NC-4.0 (ai-habitat/partnr_episodes)
- Files read: `habitat_llm/agent/env/evaluation/evaluation_functions.py`; `dataset_generation/benchmark_generation/evaluation_generation/evaluation_generator.py`; `habitat_llm/sims/collaboration_sim.py`

## Not available yet

- Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz (format exporter, L; habitat-sim and habitat-lab (MIT))
- Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules (engine, M; OmniGibson object_states + transition_rules (MIT) as the design to port)
- Goal language compiled to a verifier: BDDL/PDDL with quantifiers, temporal order and dependencies (task language, S; bddl (MIT); unified-planning (Apache-2.0))
- Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose (engine, M; none ready-made; mink IK in sandbox.run plus kinematic attach)
- Animated human avatars inside the simulated home as partners or obstacles (engine, M; human.build + motion.match figures replayed as MuJoCo mocap bodies)
- Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes (licence, M; real2sim + splat.train for filmed rooms; ReplicaCAD (CC-BY-4.0); generated houses)
- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))

What it needs, in one line: Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz; Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
25. Habitat exporter: scene dataset config, GLB stage and objects, navmesh, episodes.json.gz, Hydra YAML (exporter, effort L)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
