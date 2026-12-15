---
name: cap-x
title: CaP-X (CaP-Gym, CaP-Bench)
description: The reference benchmark for code-as-policy agents: 39 tasks over robosuite, LIBERO-PRO and BEHAVIOR; eight tiers (S1 to S4 single turn, M1 to M4 multi turn) that remove hand-made abstractions step by step; 12 models tested.
aliases: cap x
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); upstream suites keep their licences (assets); MIT (data)
---
# CaP-X (CaP-Gym, CaP-Bench)

## What it measures

The reference benchmark for code-as-policy agents: 39 tasks over robosuite, LIBERO-PRO and BEHAVIOR; eight tiers (S1 to S4 single turn, M1 to M4 multi turn) that remove hand-made abstractions step by step; 12 models tested. Performance falls as the scaffolding is removed. 977 stars, MIT, ICML 2026.

- **Tasks:** 39
- **Success check:** the wrapped suite's own success flag
- **Observations:** RGB-D and state through perception primitives, eight tiers of abstraction
- **Actions:** Python programs composing perception and control primitives, single or multi turn
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** robosuite (MuJoCo), LIBERO-PRO (MuJoCo), BEHAVIOR (Isaac Sim)
- **Robots:** Franka, two Frankas, R1 Pro
- **Definition files:** capx/envs/tasks/<robot>/<task>.py over adapters (capx/envs/adapters/robosuite_wrapper.py, libero_wrapper.py) and YAML configs
- **Assets come from:** hand-made

A task is `capx/envs/tasks/<robot>/<task>.py` (for example `franka/franka_nut_assembly.py`, `two_arm_handover.py`) over an adapter (`capx/envs/adapters/robosuite_wrapper.py`, `libero_wrapper.py`) and a YAML config (`capx/envs/configs/`). The agent's action is a Python program over perception primitives (segment, depth, point cloud, grasp proposals) and control primitives (inverse kinematics, motion planning, gripper); the tier decides which primitives exist. Success is the wrapped suite's own flag. `capx/envs/runner.py` and `launch.py` run episodes.

robosuite and LIBERO objects (MuJoCo, open), BEHAVIOR-1K assets (encrypted, Isaac Sim).

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files* for the robosuite and LIBERO tasks: they are MJCF, and the exporters apply. (1) Produce the scene and task in the suite's format. (2) Register a CaP-Gym task file and config over the existing adapter. (3) Provide the primitive set for each tier.

CaP-X measures the thing Render Box assumes: that a model writing programs against low-level tools can do robot work. Its finding, that scores fall without human-made primitives, argues for shipping primitives as operations.

### As a task an agent is given

**Asked.** The task's instruction and a tier (S1 to S4 single turn, M1 to M4 with feedback); the tier decides which primitives exist.

**Package.** A package plus `env/primitives.json` (the primitive set a tier); the submission is `policy.py`; successful low-tier programs are compiled into a skill library.

**Verifier.** The wrapped suite's own success on hidden rows; score a tier.

**Calls today.** `physics.control`, `sandbox.run`.

**Their prompt or guide.** `capgym/cap-x` `scripts/skill_library_compilation/README.md` (read): parse outputs, summarise, compile the library from successful reduced-API trials.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/cap-x/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Add three produced tasks to CaP-Gym; the paper's reference agent must score within 10 points of its figure on the nearest original task at tiers S1 and M4.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite loads the export.** On a machine with CaP-X (CaP-Gym, CaP-Bench) installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/capgym/cap-x
- Paper: https://arxiv.org/abs/2603.22435
- Licence of code: MIT
- Licence of assets: upstream suites keep their licences
- Licence of data: MIT
- Files read: `README.md`; `capx/envs/tasks/franka/franka_nut_assembly.py (tree)`; `capx/envs/adapters/robosuite_wrapper.py (tree)`; `arXiv abstract`

## Not available yet

- No perception and control primitive layer matching the tiers (grasp proposals, planner).
- No robosuite or LIBERO exporter (the gap).
- BEHAVIOR tasks need Isaac Sim and encrypted assets: equivalent tasks only.

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
8. robosuite-family exporter: generated ManipulationEnv subclass over scene.xml, composite-controller config, robomimic ... (exporter, effort M)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
