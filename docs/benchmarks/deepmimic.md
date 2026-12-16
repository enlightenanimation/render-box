---
name: deepmimic
title: DeepMimic
description: Motion imitation: a simulated character tracks a reference clip under a reward on pose, velocity, end-effectors and centre of mass, ending early on a fall.
aliases: 
systems: humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: MIT (code); MIT characters; motion clips from CMU and SFU mocap (terms not read) (assets); about 30 reference clips (data)
---
# DeepMimic

## What it measures

Motion imitation: a simulated character tracks a reference clip under a reward on pose, velocity, end-effectors and centre of mass, ending early on a fall. DeepMimic MIT (Bullet); MimicKit Apache-2.0 (adds AMP, ASE, ADD on Isaac and Newton).

- **Tasks:** unclear
- **Success check:** tracking reward (pose, velocity, end-effector, centre of mass) with early termination on a fall
- **Observations:** state and phase
- **Actions:** PD targets
- **Language instructions:** no
- **Demonstrations:** JSON motion clips

## Environment

- **Engine:** Bullet
- **Scenes:** 1
- **Objects:** 0
- **Robots:** humanoid, Atlas, T-Rex, dragon
- **Definition files:** argument files naming a character file, a motion JSON and a scene class
- **Assets come from:** hand-made

A character file, a motion file and reward weights.

Hand-made characters; clips from CMU and SFU capture.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** a humanoid MJCF.
2. **Arena.** a plane.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): reference pose by phase, the four tracking terms, early termination on torso contact.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes tracking rms from `measure.trajectory` scaled to [0, 1]; `render ale export`, `render ale lint`.

## Checks

A walk clip tracked with the published reward gives joint error under the paper's figure.

## Sources

- Code: https://github.com/xbpeng/DeepMimic
- Paper: https://arxiv.org/abs/1804.02717
- Licence of code: MIT
- Licence of assets: MIT characters; motion clips from CMU and SFU mocap (terms not read)
- Licence of data: about 30 reference clips
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

`video.mocap` and the carried motion library are an open source of clips.

## Not available yet

- Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial (asset source, M).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
24. Reference-motion set and retargeting for tracking tasks (open motion capture retargeted to the robot set), with a ... (asset set, effort M)
