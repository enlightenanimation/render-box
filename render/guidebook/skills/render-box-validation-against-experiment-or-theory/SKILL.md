---
name: render-box-validation-against-experiment-or-theory
description: Show that a simulation result can be believed: verification against an analytic case, conservation and convergence, and validation against a measurement with its uncertainty, kept apart. Use it for "check this pendulum model against theory before we report", "compare the drop test with our measurement". Not for fitting parameters to make a result agree.
---

# Validation against experiment or theory

Use it whenever a simulation result will be believed by someone: before a study is reported, before
a fitted model is used, when an engine or a setting changes. Two different questions, always kept
apart:

- **Verification:** does the solver solve its equations correctly? Answered with an analytic case,
  conservation, and convergence under refinement.
- **Validation:** do those equations describe the real thing? Answered with a measurement and its
  uncertainty.

Not for: fitting parameters to make a result agree (that is `render-box-system-identification-and-parameter-fitting`; a case used
for fitting cannot also validate); judging how a render looks.

## What done looks like

A short report with: the case and its expected number with source; the computed number; the
difference in the quantity's own unit and in per cent; the tolerance, stated before the run; results
at three resolutions with the observed order of accuracy; conserved quantities' drift; for
validation, the measurement's own uncertainty beside the simulation's. One line verdict: pass, fail,
or not established.

## Define the target first

1. Name the quantity of interest (a force, a frequency, a position at a time), not "the simulation".
2. Bound it by hand first. A result outside the hand bound is a setup error until shown otherwise.
3. Pick the nearest case in the table below; set its tolerance now (typical: 1 to 2 % for closed
   forms, 5 % for benchmark tables, the measurement's own scatter for experiments).
4. Decide the three resolutions (timestep or mesh halved twice).

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Units.** Every input and expected value carries a unit and is converted, not assumed
   (Pint, not in the image yet; careful arithmetic in `sandbox.run` today).
2. **Analytic case.** Build the smallest model of the case, run it with the op the real study will
   use (`physics.run`, `particles.batch`, `chem.run`, `crowd.run`, or `sandbox.run` for media with
   no operation yet), measure with `physics.measure` / `chem.measure`, compare.
3. **Conservation.** Energy with no damping, momentum with no external force, mass in a closed
   container: report drift per simulated second.
4. **Convergence.** Repeat at half and quarter step. Observed order
   p = ln((f1 − f2)/(f2 − f3)) / ln 2; a result still moving by more than the tolerance between the
   two finest runs is not converged. Report the extrapolated value and a grid convergence index.
5. **Cross-check.** Where a second independent solution is cheap (a closed form, a small
   finite-element script, a second engine), compare.
6. **Experiment.** Compare with a measurement of the real system or a public dataset, through
   `measure.trajectory` for motions. State both uncertainties. Use data the model was not fitted to.
7. **Sensitivity.** Vary the uncertain inputs across their ranges (`physics.batch`); say which input
   the conclusion depends on.
8. **Only then** change the case into the real problem, one difference at a time.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (the reference quantity inside its stated band; error falls at the expected order over 3 step sizes) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (the comparison times of the reference; 3 step sizes) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with validation against experiment or theory"}`; `docs_list {q: "what number passes for validation against experiment or theory"}`; `docs_list {q: "what should I do first on validation against experiment or theory"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/case.xml` · `src/reference.json` (values, band, source) · `src/compare.py`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.run {model: "src/case.xml", steps: 5000, measures: ["energy"], stride: 1}` as saved in the recipe; writes a trace and `report.json`; under a minute a level.
**Judge.** At the reference's comparison times: the quantity from `physics.measure` inside the stated band; error falls at the expected order over 3 step sizes; nothing was tuned after the reference was seen. Look at simulation and reference on one plot with the band drawn. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 an analytic case — check: within 1 percent · 2 convergence in step size — check: error falls at the expected order over 3 levels · 3 a published experiment — check: inside the experiment's uncertainty band · 4 a second quantity from the same run (lookup) — check: also inside its band with nothing re-tuned · 5 the edge of validity (lookup) — check: the write-up names where the model stops agreeing. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

Core: Fixed-base arm and gripper, Wheeled and tracked robot, Custom mechanism and hardware design, Drone and aerial vehicle, Road vehicle and driving, Rigid bodies and contact, Articulated objects and furniture, Cloth, rope and thin shells, Soft bodies and elastic solids, Liquids, Smoke, gas and aerodynamics, Granular material and powders, Heat and diffusion, Structures under load, Molecules and particles, Waves, optics and fields, Orbits and many-body gravity, Crowds, traffic and agents. Also works: Dexterous hand, Bimanual and mobile manipulator, Humanoid, Quadruped and legged robot, Boat and underwater vehicle, Soft and continuum robot, Fracture and destruction, Human body and biomechanics.

## Reference cases by physical system

Closed forms were re-derived for this sheet; benchmark-table numbers (marked by a source name) are
from memory of the cited papers and **must be re-read at the source before they gate anything**.

| System | Cases and expected numbers | Engine today |
|---|---|---|
| Fixed-base arm and gripper | static gravity torque of a horizontal link tau = m g r; free link as pendulum T = 2 pi sqrt(I/(m g d)) | `physics.run` + `physics.measure` |
| Dexterous hand | fingertip normal force at static pinch equals actuator torque over moment arm; object stays held at mu >= tan(angle) | `physics.run` |
| Bimanual and mobile manipulator | UMBmark square: path closure error after a 4 m square in both directions | `physics.run` |
| Wheeled and tracked robot | straight-line braking distance d = v^2/(2 mu g); turning radius R = L/tan(delta); UMBmark closure | `physics.run` |
| Custom mechanism and hardware design | slider-crank x = r cos(theta) + sqrt(l^2 - r^2 sin^2(theta)); four-bar Grashof s + l <= p + q; gear ratio | `physics.run` |
| Humanoid | linear inverted pendulum: omega = sqrt(g/z), 3.50 rad/s at z = 0.80 m; static stand: sum of foot forces = m g | `physics.run` |
| Quadruped and legged robot | static stand: each leg carries m g / 4; flight time vs jump height h = g t^2 / 8; Froude number v^2/(g l) | `physics.run` |
| Drone and aerial vehicle | hover: 4 T = m g (27 g Crazyflie: 0.066 N a rotor); free fall with quadratic drag terminal speed sqrt(2 m g/(rho Cd A)) | `physics.run` |
| Road vehicle and driving | braking from 100 km/h at mu = 0.8: 49.2 m; steady cornering a_y = v^2/R; understeer gradient sign | `physics.run` |
| Boat and underwater vehicle | floating draft d = m/(rho A_wp); terminal sink speed; hull speed 1.34 sqrt(LWL in ft) knots | `sandbox.run` |
| Rigid bodies and contact | block on 30 deg incline, mu 0.3: a = 2.36 m/s^2; sphere rolling: a = (5/7) g sin(theta) = 3.50 m/s^2; pendulum L = 1 m: T = 2.006 s; bounce h1 = e^2 h0 | `physics.run` + `physics.measure` |
| Articulated objects and furniture | door as physical pendulum about a tilted hinge; drawer: pull force = mu m g; limits equal observed states within 5 % | `physics.run` |
| Soft and continuum robot | cantilever tip deflection delta = F L^3/(3 E I); constant-curvature tip position from arc angle | `sandbox.run` |
| Cloth, rope and thin shells | hanging chain first mode omega = 1.2026 sqrt(g/L); catenary sag; Peirce cantilever bending length | `hair.batch` / `sandbox.run` |
| Soft bodies and elastic solids | hanging bar elongation delta = rho g L^2/(2E); Hertz contact radius a = (3 F R/(4 E*))^(1/3); Cook's membrane tip 23.96 | `sandbox.run` (scikit-fem, to add) |
| Liquids | sloshing first mode omega^2 = (pi g/L) tanh(pi h/L); Torricelli v = sqrt(2 g h); Stokes settling v = 2 (rho_p - rho_f) g r^2/(9 mu); hydrostatic p = rho g h | `particles.batch` |
| Smoke, gas and aerodynamics | lid-driven cavity Re 100: min centreline u = -0.2109 at y = 0.4531 (Ghia 1982); cylinder Re 100: St ~ 0.165, Cd ~ 1.33; flat plate Cf = 0.664/sqrt(Re_x); sphere Cd ~ 0.47 at Re 1e4 to 1e5 | `sandbox.run` |
| Granular material and powders | angle of repose (dry sand 30 to 35 deg); Beverloo W = C rho_b sqrt(g) (D - k d)^2.5 with C ~ 0.58, k ~ 1.4; system collapse runout (r - r0)/r0 = 1.24 a for a < 1.7 | `particles.batch` |
| Fracture and destruction | three-point bending stress sigma = 3 F L/(2 b d^2); plate with hole Kt = 3; Griffith sigma_f = sqrt(2 E gamma/(pi a)) | `sandbox.run` |
| Heat and diffusion | lumped cooling tau = rho V c/(h A); semi-infinite solid erf profile; NAFEMS T3: 36.6 C at x = 0.08 m, t = 32 s; cavity Nu 1.118, 2.243, 4.519, 8.800 at Ra 1e3 to 1e6 | `sandbox.run` |
| Structures under load | cantilever delta = P L^3/(3 E I), f1 = (1.875^2/(2 pi)) sqrt(E I/(rho A L^4)); Euler Pcr = pi^2 E I/L^2; NAFEMS LE1 sigma_yy = 92.7 MPa; Scordelis-Lo 0.3024 | `sandbox.run` (scikit-fem, to add) |
| Molecules and particles | ideal gas P V = N k T; equipartition (3/2) k T per atom; energy drift per ns; water 0.997 g/cm^3 and D = 2.3e-9 m^2/s at 298 K; liquid argon g(r) first peak ~3.7 A | `chem.run` + `chem.measure` |
| Waves, optics and fields | string f_n = (n/2L) sqrt(T/mu); double slit dy = lambda L/d (633 nm, 0.25 mm, 1 m: 2.53 mm); glass n = 1.5 reflects 4 % at normal incidence; Airy zero 1.22 lambda/D | `sandbox.run` |
| Orbits and many-body gravity | Kepler T = 2 pi sqrt(a^3/mu): 92.6 min at a = 6,778 km; GEO radius 42,164 km; energy and angular momentum conserved; figure-eight three-body period 6.3259 | `sandbox.run` |
| Crowds, traffic and agents | free walking speed 1.34 m/s; bottleneck specific flow ~1.3 persons/(m s); fundamental diagram shape | `crowd.run` |
| Human body and biomechanics | jump height h = g t^2/8 (0.5 s flight: 0.307 m); walking vertical force peaks ~1.1 to 1.2 body weight; passive leg swing period | `physics.run` |

## Add complexity in this order

Statics → one closed-form dynamic case → conservation → convergence → a benchmark table → a public
dataset → the person's own measurement with uncertainty → sensitivity and an uncertainty budget.

## Sub-kinds

- **Engine acceptance:** a fixed set of cases run whenever an engine version changes.
- **Study sign-off:** the case nearest to one study, plus convergence of that study itself.
- **Model validation against a log:** held-out replay (shared with `render-box-digital-twin`).
- **Benchmark reproduction:** a published table reproduced within its stated scatter.
- **Evaluation-twin check:** simulated against real success rates (Pearson r, rank violation).

## How it is verified

The skill checks itself with a planted error: halve gravity or double a mass in the case and confirm
the report fails. A validation that cannot fail is not one.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `physics.run`, `physics.batch`, `physics.measure`, `measure.trajectory`, `chem.measure`,
`particles.batch`, `crowd.run`, `sandbox.run`. To add: Pint (units), scikit-fem (independent
solutions for beams, plates and heat), SALib (sensitivity), a grid-convergence script in the shape
of the open materials-simulation skills, the contact-nets cube-toss data as a real rigid-contact
test, PyElastica's rod cases. Solvers for fluids, solids, waves and orbits are other skills'.

## Benchmarks that exercise this

Robot benchmarks check task success, not physical truth; none of the benchmarks surveyed checks a simulated number against an analytic or measured one. Closest:

- **Real2Code**: joint axis and position error against ground truth: a geometric validation.
- **DexGarmentLab**: garment keypoint thresholds per task (`Env_Validation/*.py`).
- **SimplerEnv**: sim-against-real correlation, the validation of a twin.

## Not available yet

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

Procedure in the world tree: `procedure.md` beside this page.
