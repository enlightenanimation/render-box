---
name: render-box-scripted-controller-and-trajectory
description: Make a system move the way code decides and check it against a number: follow a joint or tool path, hold a pose, track a lap, fly a figure, walk a written gait, or run a designed feedback law such as PID, LQR or MPC. Use it for "make the arm trace this square", "tune a PID to hold the drone at 2 m". Not for finding a collision-free path, a trained policy or fitting model parameters.
---

# Scripted controller and trajectory

Use it when a person wants a system to move in a way that code decides: follow a joint or tool
path, hold a pose, track a lap, fly a figure, walk with a written gait, or run a designed feedback
law (PID, LQR, MPC) and see whether it meets a number.

Not for: finding a collision-free path or a pose (that is `render-box-motion-planning-and-inverse-kinematics`,
which hands its trajectory to this skill); a policy that is trained (`render-box-reinforcement-learning-policy`);
fitting model parameters (`render-box-system-identification-and-parameter-fitting`); a film of the result
(`render-box-explainer-film-of-a-simulation`).

## What done looks like

- A controller as a file (script or gain table) and the reference it tracks, both kept with the
  model, timestep, control rate and seed.
- A closed-loop run record: commanded against measured, with tracking RMS and maximum error,
  overshoot, settling time, peak actuator effort and saturation share, and for locomotion distance,
  speed error, falls and foot slip.
- The stability report of the run: no divergence, joint limits respected, penetration under
  tolerance.
- The same controller passing at half the timestep and under the stated disturbance.

## Define the target first

Write one line before any work: system, reference, tolerance, disturbance, duration. "Panda joint 4
follows a 1 rad quintic move in 2 s with RMS under 0.01 rad and torque under 80 % of its limit."
Then choose the rung of the ladder below that can meet it, and say which simpler rung you will
show first.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Read the model.** `physics.control` with `steps: 0` and `reset: true`: actuator count and
   order (`ctrl` is one number an actuator), sensors by name, timestep. Note whether actuators are
   position servos (ctrl is a target) or motors (ctrl is a torque or thrust).
2. **Choose rates.** Control step as a whole number of simulation steps (for example 0.02 s over
   0.002 s gives `steps: 10` a call).
3. **Make the reference.** Quintic or jerk-limited between poses (Ruckig, *to add*), a minimum-snap
   polynomial for a drone, a waypoint path with speeds for a vehicle, a gait clock for legs. Sample
   it at the control step. Check it against joint, speed and acceleration limits before running.
4. **Open-loop sanity run.** `physics.run` with the first command held: does the model stand, hover
   or sit still? Fix the model before tuning a controller on it.
5. **Close the loop.** Open a session of `physics.control`; each call sends `ctrl` for one control
   interval and reads `obs.json` (qpos, qvel, sensordata, contacts, `diverged`). Compare
   `from_state` with the previous `state`. For long runs put the whole loop in one `sandbox.run`
   script that steps `mujoco` itself and writes the log, so the run is one call instead of
   thousands. *(To add: a batched rollout operation (not built), one call that plays a control file or an in-engine PD
   law over many rows.)*
6. **Measure.** `measure.trajectory` for body or site paths against the reference (`rms_m`,
   `max_m`); joint-space error, overshoot, settling and effort from the log in the script.
   *(To add: a control-metrics operation (not built).)* `physics.measure` on the saved rows for `energy`,
   `penetration`, `limits`, `contacts`, `speed`.
7. **Stress it.** Change one thing at a time: half timestep, plus or minus 20 % mass, friction
   0.4 to 1.0, a push, sensor noise, one control step of delay. `physics.batch` covers the
   start-state part today; the rest needs the script.
8. **Keep it.** Model, controller, reference, logs and measures in the world, the run outputs
   under `derived/`.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (end effector within 5 mm of the path and 1 mm at the end; zero limit violations; object within 1 cm of its goal) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (step 1000; frames at each waypoint) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with scripted controller and trajectory"}`; `docs_list {q: "what number passes for scripted controller and trajectory"}`; `docs_list {q: "what should I do first on scripted controller and trajectory"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/scene.xml` · `src/controller.py` · `src/waypoints.json` · `assets/<meshes>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.control {model: "src/scene.xml", keyframe: "home", steps: 1000, frames: 4}` as saved in the recipe; writes one session driven by `src/controller.py`: states, 4 frames and a trace; a minute or two.
**Judge.** `measure.trajectory` of the run against the planned path with `tolerance_m` 0.005. At step 1000: end error under 1 mm; `physics.measure` shows 0 limit violations and no unplanned contact. Frames at the waypoints show the pose that was asked for. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 joint-space move between two keyframes — check: reaches within 0.01 rad; 0 limit violations · 2 Cartesian waypoints — check: end effector within 5 mm along the path · 3 timing and smoothness — check: peak speed and effort inside the actuator limits · 4 a contact phase: grasp, push or step (lookup) — check: the object ends within 1 cm of its goal in 5 of 5 seeds · 5 disturbances (lookup) — check: recovers from a 10 N push within 1 s. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no one-call rollout of a control file; no joint-space tracking measure | joint RMS and max error, overshoot, settling time, peak torque share; step response against the second-order prediction |
| Wheeled and tracked robot | core | no wheel-ground model beyond Coulomb contact; tracks need Chrono | cross-track and heading error; wheel slip share; final pose error |
| Humanoid | core | no walking pattern generator, whole-body controller or predictive controller in the image; no robot model zoo; long loops need one-call rollout | distance and speed error, falls, foot slip, ZMP inside the support polygon from foot forces, push survival |
| Quadruped and legged robot | core | no gait MPC, no acados, no model zoo; scripted trot must be hand-written | speed error, body height ripple, measured contact pattern against the schedule, foot slip, push survival |
| Drone and aerial vehicle | core | no rotor, motor-lag, wind or battery model; `physics.control` cannot apply a wind wrench; no fixed-wing model | position RMS on the path, attitude and thrust saturation share, hover thrust equals weight, wind rejection |
| Road vehicle and driving | core | no vehicle model, tyre model or scenario simulator at all; MuJoCo cannot stand in for tyres | cross-track and heading error, steering rate, lateral acceleration inside the friction circle, lap or route completion |
| Dexterous hand | works | no in-hand predictive control; tendon and coupled-joint references need care | fingertip path error; contact sequence against the plan; object pose at the end |
| Bimanual and mobile manipulator | works | no synchronised multi-arm retiming; no base-plus-arm whole-body controller | relative pose error between the two tools; base path error; no unplanned contact |
| Custom mechanism and hardware design | works | closed-loop linkages need equality constraints written by hand | commanded against measured output link motion; actuator torque and speed inside the chosen motor's curve |
| Boat and underwater vehicle | works | no marine model library, waves or buoyancy by displaced volume | depth and heading error, cross-track error on a survey line, actuator saturation, terminal speed check |
| Rigid bodies and contact | works | none: the env.rollout controller mocap_weld drives a mocap body's pose each step | object final pose error; contact events at the planned times |
| Articulated objects and furniture | works | no compliance controller recipe for constrained motion | joint of the object reaches its target angle; contact force under a bound; no limit violation |
| Orbits and many-body gravity | works | no astrodynamics library here | delta-v against the analytic transfer; final orbit elements error |
| Human body and biomechanics | works | no muscle-reflex controller library | joint angle tracking against motion capture; ground reaction force shape |

Rare: Soft and continuum robot, Cloth, rope and thin shells, Soft bodies and elastic solids, Liquids, Smoke, gas and aerodynamics, Granular material and powders, Heat and diffusion, Structures under load, Crowds, traffic and agents. No fit: Fracture and destruction, Molecules and particles, Waves, optics and fields.

## Add complexity in this order

1. Position servos and a smooth reference. 2. Your own PD with gravity compensation. 3. Feedforward
from inverse dynamics (computed torque). 4. LQR about a point or a trajectory. 5. An optimised
trajectory tracked with feedback. 6. Predictive control in the loop. 7. Noise, delay and model
error. Stop at the first rung that meets the target; say which rungs were skipped.

## Sub-kinds

- **Arm and hand**: joint or tool-space trajectories, PD, computed torque, impedance.
- **Humanoid**: pendulum plan, footsteps, whole-body IK or an inverse-dynamics QP.
- **Quadruped**: gait clock, swing and stance curves, leg IK; then centroidal MPC.
- **Drone**: cascaded position, attitude and rate loops; minimum-snap paths.
- **Road vehicle**: pure pursuit or Stanley steering with a speed loop; then MPC.
- **Boat and submarine**: heading, depth and speed autopilots; line-of-sight guidance.
- **Media and continuum systems**: a controller is a boundary condition schedule (a valve, a
  heater, a moving wall); most cells are `rare` or `no`.

## How it is verified

Analytic first: a single joint under PD is a second-order system whose natural frequency and
damping follow from kp, kd and inertia; compare the step response. Then the numbers under "What
done looks like", the half-timestep rerun, and the disturbance. A picture is evidence of nothing
here: read the log.

## Benchmarks that exercise this

- **safe-control-gym** (MIT): cart-pole and quadrotor stabilisation and tracking with constraints; tracking error and violation counts. Compares PID, LQR, MPC and learned controllers on equal terms: the nearest benchmark to this row.
- **MuJoCo MPC** (Apache-2.0): about twenty predictive-control tasks; a task is solved when its cost terms fall under thresholds.
- **dm_control suite** (Apache-2.0) and **Gymnasium classic control and MuJoCo** (MIT): reward only (reward in [0,1] per step, return out of 1,000 in dm_control); usable as plants for a hand-written controller, with our own tracking measure.
- **gym-quadruped** (no licence file: study only): predictive-control test bed without a score.
- **SkillsBench** control tasks (Apache-2.0; drone planning and control, adaptive cruise control): agent tasks that end in a tuned controller.
No benchmark here reports overshoot, settling time or torque share; those stay our own measures.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `physics.control`, `physics.run`, `physics.batch`, `physics.measure`, `physics.fit`,
`measure.trajectory`, `sandbox.run` with MuJoCo, mink, Pinocchio, qpsolvers. To add, in order:
python-control and Ruckig (small), CasADi with acados, Crocoddyl, MuJoCo MPC or Judo,
Quadruped-PyMPC, PlaCo with TSID, RotorPy, Python Vehicle Simulator, F1TENTH Gym, MetaDrive.

## Not available yet

No operation exists yet for these, which the text marks (not built): a batched rollout operation; a control-metrics
operation. Where a step names one, take the route it gives for today, or say the step cannot be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

## Vehicles under a controller

`vehicle.run` drives a car (Pacejka tyres, traffic, signals; pure pursuit or MPC), a wheeled robot, a boat (current, waves, buoyancy; line-of-sight or station keeping) or a quadrotor (gusts, SO(3) control), and measures tracking, limits and saturation; a drone flies `plan.motion`'s `trajectory`.
