---
name: robotworld
title: RobotWorld
description: 84 robot-use tasks from 20 simulator integrations (manipulation, mobile manipulation, locomotion, driving, flight), each with a step budget and an executable check, packaged for Harbor since 27 November 2026.
aliases: 
systems: rigid-bodies-and-contact, bimanual-and-mobile-manipulator, quadruped-and-legged-robot, drone-and-aerial-vehicle
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: not read (code); each upstream benchmark keeps its licence (assets); not read (data)
---
# RobotWorld

## What it measures

84 robot-use tasks from 20 simulator integrations (manipulation, mobile manipulation, locomotion, driving, flight), each with a step budget and an executable check, packaged for Harbor since 27 November 2026.

- **Tasks:** 84
- **Success check:** tests/grade.py in a separate Harbor verifier reads the recorded run
- **Observations:** observations through MCP tools; simulation pauses while the agent reasons
- **Actions:** bounded robot tools with a step budget
- **Language instructions:** yes
- **Demonstrations:** reference replays for some tasks

## Environment

- **Engine:** 20 simulator integrations, MuJoCo among them
- **Robots:** arms, mobile manipulators, legged robots, cars, drones
- **Definition files:** a Harbor task folder: task.toml (version 1.0), instruction.md, robotworld-task.json, environment/docker-compose.yaml with a simulator service and an MCP client, tests/grade.py
- **Assets come from:** hand-made

`tasks/<name>/`: `task.toml` (Harbor `version = "1.0"`, an MCP server entry started for the agent, a separate verifier that first signals the simulator service to finalise), `instruction.md`, `robotworld-task.json`, `environment/docker-compose.yaml` (agent container and a `simulator` service), an MCP client bridge (`environment/client/environment/bridges/mcp.py`), and `tests/grade.py` with `shared_grade.py` and `task.json`. The simulation pauses while the agent thinks; the agent sees tools, never the checker. Upstream benchmark code is vendored under `third_party/benchmarks` and regenerated from pinned sources.

The 20 upstream simulators and suites, each under its own licence.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files* for the MuJoCo tasks, *equivalent tasks* for those on gated engines. Same steps as EFE: MJCF scene, reset, predicate, then a Harbor folder with a simulator service, an MCP tool set (observe, act, step budget) and `grade.py`.

### As a task an agent is given

**Asked.** `instruction.md` and a step budget; the simulation pauses while the agent thinks; actions go through an MCP bridge.

**Package.** A Harbor folder with a `simulator` compose service, `robotworld-task.json`, `tests/grade.py` and `tests/task.json`.

**Verifier.** `grade.py` on the finalised episode; a reference replay must get the same score on the original and on ours.

**Calls today.** As the Embodied First Exam card.

**Their prompt or guide.** `robotworldai/robotworld` (249 README candidates under `docs/native17/handoff/sources/`, not pulled).

## Checks

Rebuild `ball-tray-balance` and four other MuJoCo tasks; `grade.py` must give a reference replay the same score on the original and on ours.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (reference replays for some tasks), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with RobotWorld installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/robotworldai/robotworld
- Paper: https://arxiv.org/abs/2610.10409
- Licence of code: not read
- Licence of assets: each upstream benchmark keeps its licence
- Licence of data: not read
- Files read: `tasks/ball-tray-balance/task.toml`; `README.md`; `tasks/ball-tray-balance/tests/grade.py (tree)`; `arXiv abstract`

## Not available yet

- No Harbor task export with a simulator service and robot tools over MCP.
- No environment object with a step budget.
- Driving and flight tasks need vehicle and aerodynamic models not in the image.

What it needs, in one line: Harbor task export with a simulator service and robot tools over MCP (compose sidecar, live-episode verifier); Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
