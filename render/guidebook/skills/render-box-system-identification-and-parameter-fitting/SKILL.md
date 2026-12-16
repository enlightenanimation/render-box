---
name: render-box-system-identification-and-parameter-fitting
description: Fit the numbers of a model whose structure exists: masses, inertias, friction, damping, stiffness, motor constants, delays, from recorded motion or sensor logs, giving values with uncertainty and proof on data the fit never saw. Use it for "fit the joint friction from these logs". Not for building the model, tuning a controller or choosing randomisation ranges by taste.
---

# System identification and parameter fitting

Use it when a model's structure exists and its numbers are unknown or doubted: masses, inertias,
friction, damping, stiffness, motor constants, delays, drag, material moduli. The input is recorded
motion or sensor logs; the output is parameter values with uncertainty, and proof on data the fit
never saw.

Not for: building the model (see `render-box-real-to-sim-reconstruction-and-scene-capture` or the robot model work); tuning a
controller (controller work); choosing randomisation ranges by taste (take them from this skill's
intervals).

## What done looks like

- A parameter file: name, value, unit, bounds, confidence interval, and the log it came from.
- **Held-out error:** on a trajectory not used for the fit, position RMSE ≤ 1 cm (or joint RMSE
  ≤ 0.02 rad, torque RMSE ≤ 10 % of peak), stated beside the fit error. Held-out worse than twice
  the fit error means over-fitting.
- **Step check:** the fitted run at half the timestep stays close (`dt_half_m` in `physics.fit`).
- **Plausibility:** every mass positive, every inertia satisfying the triangle inequalities, no
  value sitting on a bound.

## Define the target first

1. What will the model be used for? Fit what that use is sensitive to, nothing else.
2. Which measured channels exist (positions, joint angles, torques or currents, IMU, video tracks),
   at what rate, with what noise?
3. Which parameters can those channels see? Run a sensitivity pass first (a `physics.batch` over
   one-at-a-time changes; SALib not in the image yet): a parameter that does not move the output
   cannot be fitted from it.
4. Which motion excites each parameter? One excitation per parameter family.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Get the target into shape.** A `physics.run` `rows.npz`, or a `render.tracks.v1` JSON of named
   points whose times fall on the model's timestep. From film: *a point-tracking operation (not built)*;
   today, tracked points from a person or a tag. Units through one converter, never assumed.
2. **Start from a prior.** Maker's data sheet, MuJoCo Menagerie values, or the material table.
   Bounds at about ±30 to 50 % for masses, a decade for friction and damping.
3. **Fit in stages, not all at once.**
   - Geometry and mass first (statics: a held pose, a weighed part).
   - Then per joint, in this order: Coulomb friction from slow sines (`joint_frictionloss`),
     viscous damping from constant-velocity segments (`joint_damping`), reflected inertia from
     small fast sines (`joint_armature`).
   - Then contact: `geom_friction` from a slide or push, start speed `qvel0` for a throw.
   Each stage is one `physics.fit` call with at most a few names; `max_evals` 300.
4. **Read the fit.** `out/fit.json` cost per iteration should fall and flatten; `rms_m` within
   `tolerance_m`; no value on a bound; `dt_half_m` passes.
5. **Validate.** Run `out/model_fit.xml` with `physics.run` on a second recorded motion and compare
   with `measure.trajectory`. Report both errors.
6. **Uncertainty.** *Today:* refit from three different starts and from each log left out; report
   the spread. *With a system-identification operation (not built) under `physics.fit` (to add):* the confidence intervals and
   the conditioning warning come with the fit.
7. **Hand over.** The parameter file and the fitted model go into the world as a new version.

For simulators that are not MuJoCo (`particles.batch`, `chem.batch`, `crowd.run`, `hair.batch`):
the same loop as a sweep. Define one scalar error against the measurement, run a coarse grid, then a
finer grid around the best, in `sandbox.run` or with CMA-ES *(not in the image yet)*.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (fit residual under 1 cm; held-out residual within 1.5 times the fit residual; parameters inside physical bounds) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (every sample of the held-out log) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with system identification and parameter fitting"}`; `docs_list {q: "what number passes for system identification and parameter fitting"}`; `docs_list {q: "what should I do first on system identification and parameter fitting"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/model.xml` · `src/fit.json` (parameters and bounds) · `assets/<measured logs>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.fit {model: "src/model.xml", target: "assets/log_a.npz", fit: ["joint_damping", "armature", "frictionloss"], tolerance_m: 0.01, max_evals: 200}` as saved in the recipe; writes fitted values, the residual and a report; minutes.
**Judge.** `measure.trajectory` of the fitted model against the held-out log with `tolerance_m` 0.01: residual within 1.5 times the fit residual. Every parameter inside its physical bounds and away from them. Look at the two curves on one plot. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 one parameter on simulated data — check: recovers the known value within 2 percent · 2 a real log, 2 to 4 parameters — check: fit residual under 1 cm · 3 a held-out log — check: residual within 1.5 times the fit residual · 4 more parameters, up to 16 (lookup) — check: no value sits on a bound · 5 a different excitation (lookup) — check: the same values within their intervals. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no control replay, no torque or joint-angle residual, no actuator gains, no intervals (a system-identification operation (not built) closes all four) | held-out trajectory: joint RMSE <= 0.02 rad, torque RMSE <= 10 % of peak; dt_half_m passes |
| Wheeled and tracked robot | core | none: `measure.odometry` fits wheel radii, track width and gyro scale and bias from a pose log, with residuals before and after | held-out path: final position error <= 2 % of distance |
| Humanoid | core | no control replay or delay parameter; PACE and ASAP need Isaac (refused) | held-out chirp: joint RMSE <= 0.03 rad; standing CoP drift |
| Quadruped and legged robot | core | no delay or gain parameter; no multi-log fit | held-out chirp RMSE; drop test settle height |
| Drone and aerial vehicle | core | MuJoCo has no rotor model in the fit list; no ULog reader | hover thrust per rotor = m g / 4; held-out acceleration RMSE |
| Road vehicle and driving | core | no tyre model in MuJoCo | steady-state circle: a_y = v^2/R within 5 % |
| Rigid bodies and contact | core | no 3D tracks from a clip; no restitution/solref parameter; one trajectory only | rms_m <= 0.01 m and dt_half_m; predict held-out tosses (contact-nets cube data) |
| Articulated objects and furniture | core | needs 3D tracks of the moving part | swing decay: predicted vs filmed angle RMSE <= 3 deg |

Also works: Dexterous hand, Bimanual and mobile manipulator, Custom mechanism and hardware design, Boat and underwater vehicle, Soft and continuum robot, Cloth, rope and thin shells, Soft bodies and elastic solids, Liquids, Smoke, gas and aerodynamics, Granular material and powders, Heat and diffusion, Structures under load, Molecules and particles, Orbits and many-body gravity, Crowds, traffic and agents, Human body and biomechanics. Rare: Fracture and destruction, Waves, optics and fields.

## Add complexity in this order

One parameter from one closed-form curve (a decay, a step) → one joint, three excitations → a whole
chain with regressors (FIGAROH, *to add*) → contact parameters → actuator gains and delay
(*needs control replay, to add*) → a posterior instead of a point (sbi, *to add*) → a learned
residual for what physics cannot explain, last and small.

## Sub-kinds

- **Actuator identification:** armature, damping, friction loss, gains, delay, per joint.
- **Inertial identification of an arm:** torque regressor, exciting trajectory, base parameters.
- **Object properties from interaction:** mass and friction from pushes, slides and tosses.
- **Black-box identification:** step or frequency response to a transfer function
  (python-control, SysIdentPy not in the image yet).
- **Material fitting:** modulus and damping from load and deflection; viscosity from a pour.
- **Calibration of sweeps:** any batch simulator against one measured number.

## How it is verified

Held-out prediction, the half-step check, physical plausibility, and one independent static check
(the fitted masses must reproduce a measured holding torque or a scale reading). For rigid contact,
the public cube-toss data (contact-nets) is the regression test: fit on some tosses, predict the rest.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: a least-squares fitting operation over rollouts (not built) behind `physics.fit`, SciPy in `sandbox.run`. To add (see
`toolkits/system-identification.md`): MuJoCo's own a system-identification operation (not built), pycma, SALib, FIGAROH,
Pinocchio's regressor, lmfit, python-control, sbi, Pint. Refused with alternatives: PACE, ASAP and
SPI-Active (all on Isaac).

## Benchmarks that exercise this

No public benchmark was found whose check is "the fitted parameters are right"; that is itself a finding.

- **SimplerEnv**: its scenes were tuned by system identification of the arm's controller so simulated and real trajectories match; its success flags only make sense after that step.
- **ROBEL**: real low-cost robots with simulated counterparts; pose and orientation error thresholds. A real-against-sim tracking target for a fitted model.
- **Sparsh TacBench**: force and slip regression from touch; a target for contact-parameter fitting.

## Not available yet

No operation exists yet for these, which the text marks (not built): a system-identification operation; a point-
tracking operation; a least-squares fitting operation over rollouts. Where a step names one, take the route it gives
for today, or say the step cannot be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

Procedure in the world tree: `procedure.md` beside this page.
