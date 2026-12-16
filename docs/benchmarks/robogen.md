---
name: robogen
title: RoboGen
description: A self-guided loop: propose a task, build its scene, decompose it, choose how to learn each step, learn it.
aliases: generative simulation pipeline
systems: rigid-bodies-and-contact, quadruped-and-legged-robot, soft-bodies-elastic-solids-and-soft-robots
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); PartNet-Mobility (research terms), Objaverse (per-object CC), text-to-3D outputs (assets); Apache-2.0 (data)
---
# RoboGen

## What it measures

A self-guided loop: propose a task, build its scene, decompose it, choose how to learn each step, learn it. 1,237 stars, Apache-2.0, ICML 2024. The paper benchmarks skill learning on 69 tasks (50 manipulation, 7 soft-body, 12 locomotion); the success figure was not re-read.

- **Success check:** per-substep reward functions the model writes against manipulation/gpt_reward_api.py; no fixed success predicate
- **Observations:** state for RL; RGB for verification
- **Actions:** motion-planning primitives or RL joint actions, chosen per substep
- **Language instructions:** yes
- **Demonstrations:** none; skills are learned per task

## Environment

- **Engine:** PyBullet in the released code (the paper names Genesis)
- **Robots:** Franka Panda, Sawyer, legged and soft robots in the paper
- **Definition files:** a task YAML (objects, sizes, joint angles, spatial relations) plus substeps.txt, substep_types.txt and one .py per substep, as in example_tasks/*
- **Assets come from:** generated

Four model-written artefacts, visible in `example_tasks/*`: (1) a task proposal from an articulated object's link and joint tree (`gpt_4/prompts/prompt_manipulation.py`: name, description, extra objects, links, joints); (2) a scene config YAML with objects, sizes, initial joint angles (`prompt_set_joint_angle.py`) and spatial relations (`prompt_spatial_relationship.py`); (3) `substeps.txt` and `substep_types.txt`, each step tagged primitive or reward; (4) one `.py` a step, either motion-primitive calls (`manipulation/gpt_primitive_api.py`) or a reward function (`gpt_reward_api.py`). Validation: a vision model checks each retrieved mesh matches its name (`gpt_4/bard_verify.py`, `verification.py`), sizes are adjusted (`adjust_size.py`), collisions resolved at load. No success predicate: a step ends when its reward is learned or the primitive returns.

PartNet-Mobility for articulated objects (research terms), Objaverse retrieval for the rest (per-object CC licences), text-to-image-to-3D when retrieval fails. Released code runs on PyBullet.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks.* (1) Scene YAML to MJCF: objects by `cad.build` or Blender, hulls by `mesh.collision`, placement checked by `physics.run`. (2) Substep reward code runs against `physics.control` observations in `sandbox.run`. (3) `model.preview` and `image.detect` give the asset check RoboGen does with a vision model. (4) Export with a verifier per substep.

RoboGen is the widest generator and the weakest verifier: it has no success check, so a task can be 'learned' without being done. Render Box's hidden verifier and instance forks are exactly what it lacks; RoboGen's asset retrieval and reinforcement learning are what Render Box lacks.

### As a task an agent is given

**Asked.** Given one articulated object, propose a task a robot could learn on it, build the scene with the objects the task needs at real sizes, split the task into substeps, and for each substep write either a predicate (a primitive can do it) or reward terms (it must be learned).

**Package.** `env/env.json`, `scene.xml`, `objects.json`, `robot.json`, `task.json`, `reset.json`, `observe.json`; `task.json.substeps[]` each `{text, kind: primitive | reward, predicate | reward}`; every object size in metres in `objects.json`.

**Verifier.** RoboGen has no success check; ours adds one: sizes inside a hidden range by category; no penetration at reset; each substep predicate false at its start and reachable (joint sweep or oracle); the final predicate true only after the last substep.

**Calls today.** `cad.build`, `mesh.collision`, `physics.run`, `physics.batch` (joint sweeps), `sandbox.run`.

**Their prompt or guide.** `Genesis-Embodied-AI/RoboGen` `gpt_4/prompts/` (9 prompt files; `prompt_manipulation.py` read by heads).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/robogen/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Generate 20 RoboGen-style tasks; each scene loads, settles and renders, and each substep's reward increases under a scripted solution on 20 seeds.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** RoboGen cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/Genesis-Embodied-AI/RoboGen
- Paper: https://arxiv.org/abs/2311.01455
- Licence of code: Apache-2.0
- Licence of assets: PartNet-Mobility (research terms), Objaverse (per-object CC), text-to-3D outputs
- Licence of data: Apache-2.0
- Files read: `gpt_4/prompts/prompt_manipulation.py`; `example_tasks/Adjust_Chair_Position/task_Adjust_Chair_Position/substeps.txt (tree)`; `gpt_4/bard_verify.py (tree)`; `arXiv abstract`

## Not available yet

- No articulated-object maker and no open articulated set.
- No open object library to retrieve from with physical sizes.
- No trainer: model-written rewards cannot be learned at scale.
- No motion-planning primitive layer.

What it needs, in one line: Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check; Open object library to retrieve from, with physical size, mass and placement annotations

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
