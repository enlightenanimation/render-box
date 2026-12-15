---
name: render-box-benchmark-environments
description: Produce the environments of a robot benchmark (LIBERO, Meta-World, robosuite, ManiSkill, the Control Suite, Habitat and 290 more) with Render Box: look up the suite's verdict and page, write the scene, objects, resets, success check and frozen episodes as files in a world, prove them, and ship each task with a hidden verifier. Use when asked to rebuild, extend or generate tasks for a named robot or embodied-agent benchmark.
---

# Produce a benchmark's environments

A benchmark environment is nine parts: a scene, its objects, a robot with a controller, a task statement, a reset
distribution, observations, a success check, a frozen list of evaluation episodes, and a reference solution. Render
Box makes each part as source files in a world and proves it with its own check. One engine runs them: MuJoCo.
Read `render-box-worlds` and `render-box-robotics-export` first; this skill adds the benchmark around them.

## Look the suite up before anything else

- `docs/benchmarks/catalogue.json`: every catalogued benchmark (298) with its engine, definition files, success
  check, licences, verdict and what it needs. [Benchmarks by family](families.md) is the same list as tables.
- `docs/benchmarks/<slug>.md`: one page for each of 183 major and notable suites: how it defines an environment, the steps
  that produce it here, the checks, and what is not available yet.

A verdict says how far today's operations reach. Nothing in the catalogue was run; treat a verdict as a reading.

| Verdict | Meaning | What you deliver |
| --- | --- | --- |
| today | The suite's scenes are MJCF or its tasks are files a verifier scores | The environment files and an ALE task for each |
| with small additions | The scene, objects, resets and success check can be made; a runtime, controller or exporter is missing | An equivalent task on MuJoCo, with what differs named |
| needs an engine | The suite depends on a simulator this image does not carry (driving, room-scale navigation, soft bodies with a robot) | Assets and scene geometry only; say so |
| blocked | The engine or the assets are licence-gated | Nothing copied; an equivalent from open assets if asked |

State the form before you start: **native files** (the suite's own code could load what you write) or an
**equivalent task** (the same task on MuJoCo, scored by your verifier). Check the licence of code, assets and data
on the page: copy no asset whose licence is research-only, non-commercial or unstated; remake it.

## Lay the environment out in the world

Keep one environment in one world version, beside the `ale/`, `visible/`, `hidden/` and `solution/` paths of the
export skill. These are plain files you write in [one form](package-form.md): `render env lint` checks them, the
loader (`rbenv`) resets and steps them, and `env.rollout` scores a policy on them.

| Path | Holds |
| --- | --- |
| `env/env.json` | id, units (m, kg, s), `sim_hz`, `control_hz`, horizon, the engine version, and each file below with its SHA-256 |
| `env/scene.xml`, `env/assets/` | MJCF that includes the robot and every object; meshes and textures |
| `env/objects.json` | A row an object: body, category, fixture or movable, how it was made (operation and run), mass, friction, joints with ranges, the open and closed thresholds of a drawer or door, named regions (each a site of the same name in the MJCF), licence |
| `env/robot.json` | Robot, base pose, end-effector site, actuators, controller and gains, action low and high |
| `env/task.json` | The instruction in several phrasings; goal values the agent may see |
| `env/reset.json` | Fixed values; variables (a body's position on a named surface, a yaw range, a goal site) with their ranges; rejection rules (penetration, a minimum distance between two draws); settle steps; count and seed |
| `env/observe.json` | Observation keys with dimension; cameras with size |
| `hidden/success.json` | The success rule as data: and, or, not, held for n steps, over distance, height, joint range, on a region, inside a region, contact, upright |
| `hidden/episodes.npz` | The frozen evaluation list drawn once from `reset.json`: `states` [N, nq + nv], and a named column for each model edit (a goal site's position is not state) |
| `hidden/verify.py` | Loads the submission, rolls it out on the episodes, scores `success.json`, writes the reward |

`env/**` is what the agent sees; `hidden/**` is the verifier's. 176 worked packages are in `examples/<slug>/`: 168 in [one form](package-form.md) (a control loop, or a
symbolic scene graph), 162 of them loaded and stepped, and 8 in its [answer form](package-form.md#the-answer-form) (a prompt and inputs, an answer scored by the suite's metric), each with a `README.md` of its calls: manipulation (libero, robosuite
and eleven more), locomotion, flight, driving and household suites. The folder name is the suite's slug. Copy the nearest. 99 are template-made: see the end of [families](families.md).

## The steps

1. **State the target** in one line: suite and task, native or equivalent, and which of the five checks below you
   will pass. Read the suite's page.
2. **Start small.** The robot on a plane with one object: `env/scene.xml`, `env/robot.json`. `world_create`; after
   that every change is a `world_change`. Robot MJCF: robosuite's models are carried in the image as assets
   (`sandbox.run` with `/opt/tools/gfx/bin/python` reads them; never import robosuite), or write your own.
3. **Prove the scene is stable** before building on it: `physics.run` with `measures` penetration, energy,
   limits, speed and 4 `frames` from the task's cameras.
4. **Make each object.** `cad.build` for a part from code, then `mesh.collision` for its hulls; Blender for a
   textured asset; `real2sim.reconstruct` and `real2sim.fit_pose` for a filmed room. `mesh.collision` writes no
   mass, inertia or friction and one free body: write those, and every joint of a drawer or door, into the MJCF
   yourself, then sweep the joint with `physics.run`.
5. **Write the reset distribution** and sample it in `sandbox.run` (MuJoCo and Gymnasium are in that
   interpreter): 1,000 draws, the share rejected, every kept state settled and stable. Freeze the evaluation list.
   `physics.batch` runs the frozen states as rows to confirm none diverges.
6. **Write the success rule** and test it both ways: false on every frozen reset, true after the reference solution.
7. **Look through the policy's eyes.** A `physics.control` session: `reset`, set `qpos` and `qvel` from a frozen
   row, hold `ctrl` for a few steps, `frames` true. That is the observation and the picture a policy would get.
8. **Write the reference solution** (`solution/policy.py` with `act(obs, step)`) and the verifier. `env.rollout`
   runs a policy file on the frozen episodes; the verifier scores the same way inside the task image.
9. **Add one thing a version**, comparing with the parent (`world_diff`, `world_compare`): real meshes, joints,
   the reset distribution, the predicate, cameras, the controller, the frozen list, hidden instances. A suite is
   `world_group_open` with a task a member.
10. **Export.** `world_export`, `render ale export`, `render ale lint`, as `render-box-robotics-export` teaches:
    the empty submission scores 0 and the oracle 1. An instance that changes only a pose or a seed is a row of
    `episodes.npz`; one that changes files (another mesh, another light) is a fork.

## Limits that shape the work

- `physics.run` (up to 256 rows) and `physics.batch` (up to 65,536 rows) hold `ctrl` constant for the whole run:
  they settle, sweep resets and test stability. They do not roll out a policy.
- `physics.control` sets only `qpos`, `qvel` and `ctrl`, one world a session, a step a call. It moves no mocap
  body and switches no weld, so drive an arm through position actuators, or solve inverse kinematics with mink
  in `sandbox.run` and send joint targets.
- `particles.batch` fills a block of fluid or grains over a plane and does not touch a MuJoCo robot.
- Frames come from at most 4 cameras; photoreal frames are Blender's, not the simulator's.

## By family

| Family | Suites | Route today |
| --- | --- | --- |
| Tabletop manipulation on MuJoCo | LIBERO, robosuite, robomimic, RoboCasa, Meta-World, Franka Kitchen, Adroit, ALOHA | Scene, objects, resets, predicate and frozen states as above; native scene files where the suite loads MJCF by path |
| Manipulation on another engine | ManiSkill, CALVIN, RoboTwin, SimplerEnv, RLBench | Equivalent tasks on MuJoCo from re-made assets; the suite's own class and its engine are not produced |
| Locomotion and control | Gymnasium MuJoCo, Control Suite, HumanoidBench, MuJoCo Playground, legged_gym | The model and its reset noise run today (`count`, `qpos_noise`, `qvel_noise`); reward and training loops live in `sandbox.run` |
| Household and navigation | AI2-THOR, ALFRED, Habitat, BEHAVIOR-1K, VirtualHome | Room and object geometry, a symbolic goal as data, single-room equivalents; no navmesh and no house-scale engine |
| Agentic and generative | ALE, GenSim, RoboGen, Eureka, Code as Policies | Render Box is the generator: each generated task is a world version with its own checks; ALE export is native |
| Deformable, driving, flight | SoftGym, PlasticineLab, CARLA, MetaDrive | Cloth and rope run as MuJoCo flex bodies in the loader; a road network rides as `env/roads.json` for the OpenSCENARIO exporter and is not stepped here; fluids and flight: assets only |

## When the agent writes the environment

In GenSim, RoboGen, Eureka, Code as Policies and their kin a model writes the task, the reward, the object or the
robot program, and something accepts it. [Seventeen task cards](agent-built-tasks.md) give each one as a task:
what is asked, the package, what the verifier accepts, the calls. The rule they share: the agent writes
`hidden/success.json` and the oracle first, then both move out of its reach, and acceptance is measured (resets
with no penetration, success false at every start, the oracle succeeding on most).

## Household scenes

Build a room or house in one `sandbox.run` script with MuJoCo's model-editing interface (`mujoco.MjSpec`; read its
documentation for the call names): attach each furniture and object model under a prefix such as
`kitchen/fridge_0/` so copies do not collide. Run the scene test (`physics.run`) before any task is sampled. Keep
a symbolic goal as data beside the package (a `.bddl` file as `env/task.bddl`); predicates over poses, region
sites and joints (on top, inside, next to, open) are yours to evaluate; cooked, frozen and filled need a state
layer that does not exist.

## Prove it equals the original

Five checks, cheapest first; write the numbers to `hidden/reference/equivalence.json`. Run 1, 2 and 5 in
`sandbox.run`; 3 and 4 need the suite's code or demonstrations run once outside Render Box.

1. **Model parity.** Compile both models; compare counts (nq, nv, nu, bodies, geoms) and every mass, inertia,
   joint range, actuator gain and friction. Pass: within 1 %, differences listed.
2. **Reset statistics.** 1,000 resets a side: support inside the original's bounds, a two-sample
   Kolmogorov–Smirnov statistic under 0.06 a variable, rejection share within 2 points, no reset already solved.
3. **Open-loop replay.** From a published demonstration's first state, apply its actions; score with
   `measure.trajectory`. Pass: object and end-effector rms under 1 cm over the first second, the same final
   success on 95 % of demonstrations.
4. **Reference-policy success.** The same scripted expert on both, 200 episodes a task: success rates within
   7 points; a random and a zero policy match too.
5. **Observation parity.** The same state on both sides: proprioception equal to 1e-6, camera intrinsics and
   pose equal; image similarity reported, never a blocker.

Claim an equivalent task only with 1 to 4 passed, and name what differs (engine, renderer, assets).

## Not available yet

The lint (`render env lint`), the loader (`rbenv.Core`, `rbenv.register`), the rollout (`env.rollout`), three
task-space controllers and the exporters ([the form](package-form.md) says what each takes) exist. These do not;
`catalogue.json` lists each as a build with the suites it would unlock. Do not call them or promise their output.

- Exporters to BDDL, robosuite, URDF and USD; a velocity reward in the MJX and Isaac Lab forms.
- A policy trainer beyond `policy.train`'s small CPU policies; segmentation frames.
- An articulated-object maker; mass, inertia and friction from `mesh.collision`.
- Navmesh and room-scale engines; a robot coupled to liquid or grains; a driving or flight engine.
