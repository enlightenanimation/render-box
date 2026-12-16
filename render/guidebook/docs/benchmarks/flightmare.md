---
name: flightmare
title: Flightmare and the DodgeDrone challenge
description: Agile quadrotor flight through obstacle fields; own dynamics, Unity pictures.
aliases: agile quadrotor, flightmare
systems: drone-and-aerial-vehicle
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); Unity scene binaries (terms not read) (assets); none (data)
---
# Flightmare and the DodgeDrone challenge

## What it measures

Agile quadrotor flight through obstacle fields; own dynamics, Unity pictures. MIT.

- **Tasks:** 2
- **Success check:** DodgeDrone: distance flown through an obstacle field without collision
- **Observations:** state or images
- **Actions:** thrust and body rates
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** own quadrotor dynamics with Unity rendering
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** quadrotor
- **Definition files:** C++ env classes with YAML configs; obstacle fields as CSV
- **Assets come from:** procedural obstacle fields

C++ environments with YAML; obstacles listed in CSV.

Procedural obstacle fields.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** Menagerie quadrotor.
2. **Arena.** spheres and boxes from a seeded sampler.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): body-rate and thrust actions, progress reward, collision termination.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes distance flown without collision scaled to [0, 1]; `render ale export`, `render ale lint`.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/flightmare/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

A published policy's success rate by obstacle density.

## Sources

- Code: https://github.com/uzh-rpg/flightmare
- Paper: https://arxiv.org/abs/2009.00563
- Licence of code: MIT
- Licence of assets: Unity scene binaries (terms not read)
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Drone aerodynamics as per-step forces (thrust map, drag, ground effect, downwash); physics.control cannot apply forces (engine, S).
- Batched camera rendering for vision policies (thousands of frames a second) (scale, L).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
