---
name: safe-control-gym
title: safe-control-gym
description: Cart-pole and quadrotor stabilization and tracking with constraints, disturbances and symbolic models for control-theory baselines.
aliases: safe control (cartpole, quadrotor), safe control gym
systems: drone-and-aerial-vehicle
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); MIT (Crazyflie URDF) (assets); none (data)
---
# safe-control-gym

## What it measures

Cart-pole and quadrotor stabilization and tracking with constraints, disturbances and symbolic models for control-theory baselines. MIT.

- **Tasks:** 3
- **Success check:** tracking error and constraint-violation counts
- **Observations:** state
- **Actions:** thrusts or force
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** PyBullet with CasADi symbolic models
- **Scenes:** 1
- **Objects:** 0
- **Robots:** cart-pole, 1D, 2D and 3D quadrotor
- **Definition files:** YAML task configs (stabilization or trajectory tracking, constraints, disturbances) over base env classes
- **Assets come from:** hand-made

YAML task configs over base classes; CasADi dynamics beside PyBullet.

Hand-made.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** cart-pole MJCF as a program; Menagerie Crazyflie.
2. **Arena.** none.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): tracking cost, constraint-violation count, disturbance schedule.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes rms error and violations scaled to [0, 1]; `render ale export`, `render ale lint`.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/safe-control-gym/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

LQR on cart-pole gives the same rms as the suite's.

## Sources

- Code: https://github.com/learnsyslab/safe-control-gym
- Paper: https://arxiv.org/abs/2109.06325
- Licence of code: MIT
- Licence of assets: MIT (Crazyflie URDF)
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Drone aerodynamics as per-step forces (thrust map, drag, ground effect, downwash); physics.control cannot apply forces (engine, S).
- Cost signal and constraint budget beside reward in the environment package and verifier (safe RL) (verifier, S).
- PyBullet in its own interpreter for native loading of Bullet suites; the image refuses pybullet beside MuJoCo (engine, S).

What it needs, in one line: Drone aerodynamics as per-step forces (thrust map, drag, ground effect, downwash); physics.control cannot apply forces; Cost signal and constraint budget beside reward in the environment package and verifier (safe RL)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
