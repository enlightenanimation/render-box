---
name: render-box-motion-planning-and-inverse-kinematics
description: Find a pose or a path that respects geometry: joint angles that put a hand, foot or tool at a target, a collision-free motion, a timed trajectory inside speed and acceleration limits, a route around obstacles, a human motion fitted onto a robot. Use it for "joint angles to reach this point", "a path from the shelf to the bin without hitting the table". Not for the feedback law that follows the path, grasp choice or a learned planner.
---

# Motion planning and inverse kinematics

Use it when a person wants a pose or a path that respects geometry: joint angles that put a hand,
foot or tool at a target; a collision-free motion from here to there; a timed trajectory inside
speed, acceleration and jerk limits; a route for a vehicle around obstacles; a human motion fitted
onto a robot.

Not for: the feedback law that follows the path (`render-box-scripted-controller-and-trajectory`); grasp
choice or task sequencing (the manipulation skills); a learned planner; crowd routes (`crowd.run`
and the agents system).

## What done looks like

- **IK**: joint values with position error under 1 mm and orientation error under 0.5 degrees (or
  the stated tolerance), every joint inside its limits with a stated margin, minimum self and scene
  distance above a clearance (for example 0.01 m).
- **Path**: a sequence of configurations with no collision at a stated resolution, its length,
  minimum clearance and planning time; a stated reason when no path was found in the time limit.
- **Trajectory**: positions, velocities and accelerations sampled at the model timestep, all inside
  limits, with total duration.
- **Proof in physics**: the trajectory played in the simulator reaches the goal within tolerance
  with no unexpected contact.

## Define the target first

State: the model and which frame must go where (site or body name, pose, tolerance); what may and
may not touch; limits (joint, speed, acceleration, jerk, torque); time budget; and what is fixed
(base, feet, a held object). Then pick: IK only, IK plus interpolation, a sampling planner, or an
optimiser.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Prepare geometry.** Collision shapes must be simple and convex: `mesh.collision` for meshes.
   List the pairs allowed to touch (neighbouring links, the gripper and its object).
2. **Read the model.** `physics.control` with `steps: 0`: joint order, limits, site names.
3. **Solve IK** in `sandbox.run` with `mink` (in the image): a frame task for each target, a
   low-weight posture task, configuration and velocity limits, a collision-avoidance limit;
   iterate the QP until the error is under tolerance; try several seeds. `pin` (Pinocchio) gives
   Jacobians and `coal` distances when needed. *(To add: an inverse-kinematics operation.)*
4. **Plan a path** when a straight joint-space line collides: a sampling planner with a validity
   check on MuJoCo or coal (OMPL or VAMP, *to add*; a short RRT-Connect in the script works today
   for low-dimensional cases). Shortcut and smooth; keep the raw path as fallback.
   *(To add: a path-planning operation.)*
5. **Time it.** Jerk-limited retiming through the waypoints (Ruckig, *to add*) or a quintic today.
   *(To add: a time-parametrisation operation.)*
6. **Re-check densely.** Collision and limits at every sample of the timed trajectory, not only at
   the planner's waypoints.
7. **Play it in physics.** A `physics.control` session, or one `sandbox.run` script stepping
   MuJoCo with position targets; then `measure.trajectory` against the planned site path and
   `physics.measure` for `contacts`, `penetration` and `limits`.
8. **Keep** model, targets, path, trajectory and the reports together in the world.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (pose residual under 1 mm and 0.5 degree; zero collisions at 1 cm path resolution; limits hold on replay) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (every 1 cm of the path; the last step of the replay) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with motion planning and inverse kinematics"}`; `docs_list {q: "what number passes for motion planning and inverse kinematics"}`; `docs_list {q: "what should I do first on motion planning and inverse kinematics"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/scene.xml` · `src/plan.py` · `src/goals.json` · `assets/<meshes>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `sandbox.run {entry: "src/plan.py"}` as saved in the recipe; writes the path as joint positions over time and `plan.json`; seconds.
**Judge.** From `plan.json`: pose residual under 1 mm and 0.5 degree; every joint inside its limits; clearance at least 1 cm. Replay through `physics.control`, then `physics.measure`: 0 unplanned contacts, and `measure.trajectory` within 5 mm of the plan. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 inverse kinematics for one pose — check: residual under 1 mm and 0.5 degree, inside limits · 2 free-space path — check: 0 collisions at 1 cm path resolution · 3 obstacles from collision hulls — check: clearance at least 1 cm along the path · 4 time parametrisation (lookup) — check: speed and acceleration limits hold on replay · 5 grasp or path constraint (lookup) — check: constraint error under 2 mm along the path. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no sampling planner, no retimer, no wrapped IK or path operation, no verifier of clearance | pose error under 1 mm and 0.5 degrees, limits margin, minimum clearance, dense collision re-check, goal reached in physics |
| Bimanual and mobile manipulator | core | no planner for 14 or more joints with a closed kinematic chain when both hands hold one object | relative tool pose held within tolerance along the path; clearance; base inside its footprint limits |
| Wheeled and tracked robot | core | no planner recipes; Nav2 is too heavy for a call | path clear of obstacles by the footprint plus margin; curvature under the turning limit; goal pose error |
| Humanoid | core | no human-to-robot retargeting; no footstep or contact planner; `motion.retarget` serves film figures only | task errors, centre of mass over the support polygon, limits margin, no self-collision, static pose holds in physics for 5 s |
| Quadruped and legged robot | core | no foothold or body-path planner over terrain | every foothold inside leg reach; body clears terrain; planned contacts match measured contacts |
| Drone and aerial vehicle | core | no minimum-snap generator or 3D planner packaged; no thrust-feasibility check | clearance to obstacles by vehicle radius plus margin; thrust and tilt inside limits along the trajectory; gates passed in order |
| Road vehicle and driving | core | no planner, road format reader or scenario simulator in the image | no collision by the vehicle footprint; curvature under the steering limit; speed profile inside the friction circle; comfort limits |
| Dexterous hand | works | no grasp-pose optimiser; coupled joints and tendons need custom tasks | fingertip position error; no finger-finger penetration; contacts on the intended links |
| Custom mechanism and hardware design | works | closed-loop linkage IK needs loop constraints; no workspace or singularity report | reachable workspace volume; loop-closure residual under 1e-6 m; no interference over the range |
| Boat and underwater vehicle | works | no marine guidance library; no current-aware planner | cross-track error with a current; turning radius respected; depth and obstacle clearance |
| Rigid bodies and contact | works | no SE(3) planner packaged | path collision-free at 1 mm resolution; the classic piano-mover case solved |
| Articulated objects and furniture | works | no constrained planner for motion along an object's joint | gripper stays on the handle frame within tolerance over the opening; object joint reaches target |
| Orbits and many-body gravity | works | no astrodynamics library here | arrival position error; delta-v against the analytic optimum |
| Crowds, traffic and agents | works | agents use social force only; no global route planner around complex maps | reached share, stuck share, collisions |
| Human body and biomechanics | works | no marker-to-skeleton IK recipe | marker residual under 0.02 m RMS; joint angles inside anatomical ranges |

Rare: Soft and continuum robot, Cloth, rope and thin shells, Granular material and powders, Molecules and particles. No fit: Soft bodies and elastic solids, Liquids, Smoke, gas and aerodynamics, Fracture and destruction, Heat and diffusion, Structures under load, Waves, optics and fields.

## Add complexity in this order

1. One pose, fixed base, no obstacles. 2. Joint limits and a posture preference. 3. Self-collision.
4. Scene obstacles. 5. A path between two poses. 6. Timing with limits. 7. Constraints along the
path (keep a cup upright, a straight tool line). 8. Floating base with contacts (feet planted,
balance). 9. Moving obstacles or replanning.

## Sub-kinds

- **Arm reach, pick and place**: the core case.
- **Cartesian process path** (weld, wipe, draw): straight tool motion; plan in tool space.
- **Whole-body pose** for a humanoid or quadruped: feet and centre of mass as tasks.
- **Leg IK for gaits**: analytic three-joint solution.
- **Hand and finger poses**: many joints, coupled tendons; optimisation-based IK.
- **Vehicle and drone routes**: A*, hybrid A*, RRT* in the plane or in 3D; minimum-snap through
  gates; kinodynamic limits.
- **Retargeting**: human motion to robot joints is IK over a whole clip (GMR, PyRoki).
- **Closed chains and mechanisms**: loop-closure constraints (PlaCo, MuJoCo equality constraints).

## How it is verified

IK: forward kinematics of the answer in MuJoCo, error against the target; limits margin;
`mj_geomDistance` or coal for clearance. Analytic case: a planar two-link arm has two closed-form
solutions; the solver must return one of them. Path: re-check at 1 to 2 mm or 1 degree resolution;
compare length with the straight line; success rate and time over a set of seeded start and goal
pairs (MotionBenchMaker-style). Trajectory: limits by finite differences; play in physics.

## Benchmarks that exercise this

The catalogue holds no motion-planning benchmark. Nearest entries:
- **Gymnasium-Robotics Fetch** (MIT): `is_success` when the achieved goal is within a threshold of the wanted one: a reach target a planner can be scored on.
- **CommonRoad** (BSD-3-Clause tools): planning problems for cars, scored by cost functions and a drivability and collision checker.
- **MetaDrive** (Apache-2.0): arrival without crash or leaving the road.
- **nuPlan** and **NAVSIM**: planner scores from collisions, progress and comfort.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: mink 1.4.0, Pinocchio 4.1.0, coal 3.0.3, qpsolvers with daqp, SciPy, in `sandbox.run`;
`mesh.collision`; `physics.control`; `measure.trajectory`. To add: Ruckig, OMPL, VAMP, RoboPlan,
TOPP-RA, PyRoki, Drake (Graphs of Convex Sets), GMR, PythonRobotics recipes for vehicles. cuRobo
v2 (GPU) waits on a licence decision: its file now reads Apache-2.0.

## Not available yet

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

`plan.motion` (grid and multi-robot A*, RRT-Connect, IK, minimum snap, retiming) and what it does not plan: [planners.md](planners.md).

Procedure in the world tree: `procedure.md` beside this page.
