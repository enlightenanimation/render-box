---
name: embodied-first-exam
title: Embodied First Exam (EFE)
description: An exam for coding agents on robots: 1,156 tasks in 35 suites on 47 robots.
aliases: embodied first exam
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); per suite; BEHAVIOR-1K, LIBERO, Meta-World and others keep their terms (assets); MIT (data)
---
# Embodied First Exam (EFE)

## What it measures

An exam for coding agents on robots: 1,156 tasks in 35 suites on 47 robots. The agent may control the robot directly, write code that controls it, or train a policy. The best of eight agents scores 34% on the 456 core tasks. 373 stars, MIT. Nine suites are new (RoboPaint, RoboARC, Panda Dynamic Scenes, two Embodied Olympics, DexHand, roboEngineer, Embodied Safety Exam, iSpatialGym); the rest wrap existing suites (BEHAVIOR-1K, LIBERO, Meta-World and others).

- **Tasks:** 1156
- **Success check:** the live episode is graded by the simulator service and written to final.json; tests/test.sh in a separate verifier
- **Observations:** robot observations over MCP tools; privileged, standard and realtime settings
- **Actions:** direct commands, written controller code or a trained policy
- **Language instructions:** yes
- **Demonstrations:** an oracle per task

## Environment

- **Engine:** MuJoCo for the original suites; others per wrapped suite
- **Robots:** 47 robots
- **Definition files:** a Harbor 1.3 task folder per instance: task.toml, instruction.md, environment/docker-compose.yaml with a sim service (sim/task.json, instance.npz) and an MCP manifest, tests/, solution/oracle
- **Assets come from:** hand-made

One Harbor task folder an instance and setting (1,659 `task.toml` files), for example `tasks/abc-sim/abc-sim-ball-tray-i00-standard/`: `task.toml` (Harbor 1.3; `[metadata]` names simulator, robot, protocol `eai-standard/3.0`, seeds allowed and seeds the oracle covers), `instruction.md`, `environment/docker-compose.yaml` with three services (the agent's container, a `sim` service holding `sim/task.json` and `instance.npz`, a resource monitor), `environment/efe_mcp/manifest.json` (the robot's tools over MCP), `tests/` (a separate verifier that reads the live episode's `final.json`, `episode.jsonl`, `trajectory.npz` and `replay.mp4` collected from the sim service), `solution/` (an oracle trajectory). Settings differ in what the agent sees: privileged, standard, realtime. `ci_checks/benchmarks/<suite>/` holds invariants per suite, such as a leak check.

Original suites are MuJoCo scenes written for the exam; wrapped suites keep their own assets and terms.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files* for MuJoCo suites, once a Harbor exporter with a simulator service exists. (1) Scene, robot and reset as MJCF and `instance.npz`-style state. (2) Stability by `physics.run`. (3) Success predicate as code over the trajectory. (4) Oracle by a scripted controller in `sandbox.run`. (5) Export the folder with compose, the MCP manifest and the verifier.

### As a task an agent is given

**Asked.** `instruction.md`; the agent reaches the robot only through five MCP tools (`spec`, `observe`, `submit`, `kinematics`, `finish`) and is graded on the live episode.

**Package.** A Harbor folder: `task.toml`, `instruction.md`, `environment/docker-compose.yaml` (agent, `sim`, monitor), `environment/sim/{task.json, instance.npz}`, `environment/efe_mcp/manifest.json`, `tests/`, `solution/`. See the build list.

**Verifier.** Separate container, no network: reads `final.json`, `episode.jsonl`, `trajectory.npz`, `replay.mp4` collected from the `sim` service and re-scores the predicate on the recorded states.

**Calls today.** Scene, reset and predicate as in `examples/libero`; nothing serves the simulator.

**Their prompt or guide.** `mll-lab-nu/embodied-first-exam` `AGENTS.md` (11.4 KB, read by heads) and one task folder read in full.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/embodied-first-exam/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Export ten new Panda Dynamic Scenes-style tasks; Harbor's oracle agent scores 1 and its no-op agent 0 on each, and the suite's own invariant checks pass.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (an oracle per task), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with Embodied First Exam (EFE) installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/mll-lab-nu/embodied-first-exam
- Paper: https://arxiv.org/abs/2611.12177
- Licence of code: MIT
- Licence of assets: per suite; BEHAVIOR-1K, LIBERO, Meta-World and others keep their terms
- Licence of data: MIT
- Files read: `tasks/abc-sim/abc-sim-ball-tray-i00-standard/task.toml`; `README.md`; `tasks/abc-sim/abc-sim-ball-tray-i00-standard/environment/sim/task.json (tree)`; `arXiv abstract`

## Not available yet

- No Harbor task export with a simulator service and robot tools over MCP.
- No environment object to serve as that simulator.
- No deformables for RoboARC (rope, cloth), no opponents for the match suites.

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
