---
name: render-box-engineering-report-with-plots
description: Write the document a reviewer signs off from simulation results: a client report, a design review pack, a lab report, a methods appendix, with each claim tied to its evidence. Use it for "write up the tip-over study for the client", "a methods appendix for these runs". Not for an explainer film, an interactive page or the study itself.
---

# Engineering report with plots

Use it when the deliverable is a **document a reviewer signs off**: a simulation report for a client, a
design review pack, a lab report, a methods appendix. It takes results that exist (or orders the missing
runs) and turns them into claims with evidence.

Not for: an explainer film (`render-box-explainer-film-of-a-simulation`), an interactive page (Interactive simulation
demo), or the study itself (`render-box-single-simulation-study`, `render-box-parameter-sweep-robustness-and-design-optimisation`). If no run exists yet, do that row
first and come back.

## What done looks like

1. A PDF (and its source) with these sections: question and acceptance criteria, model and assumptions,
   inputs with units, discretisation, verification, validation, results, sensitivity, limits, conclusion.
2. **Every number in the text is produced by code from a run file** named in an appendix with its hash;
   no number is typed by hand. A check script re-derives each quoted number and finds zero mismatches.
3. A convergence table with at least 3 resolutions (time step or mesh), the observed order, and an error
   band on each headline number. For a MuJoCo result: `dt`, `dt/2`, `dt/4`.
4. A balance check that fits the physics: energy drift, mass or momentum conservation, reaction forces
   equal to applied loads, with the residual stated.
5. Every plot has labelled axes with units, a legend, a caption that states the finding, and reads in
   greyscale. No jet or rainbow colour map on a field.
6. The conclusion answers the question in one sentence with the margin ("peak stress 182 MPa, 27% under
   the 250 MPa limit, +/- 4% from mesh").
7. The document rebuilds from source in one call and gives the same bytes for the figures.

## Define the target first

- **Decision**: what will someone do with this report (approve a design, choose a gain, pass a lab)?
- **Acceptance criteria**: the numbers and limits that decide it, with units.
- **Reader**: client, reviewer, examiner. That sets length and how much method goes in an appendix.
- **Evidence list**: each claim -> the run, the measure and the figure that supports it. A claim with no
  line here is cut or a run is ordered.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. Collect the runs: `out/rows.npz`, `out/measures.json`, `out/report.json` from `physics.run` or
   `physics.batch`; `out/fit.json` from `physics.fit`; `out/metrics.json` from `chem.measure` or
   `measure.trajectory`; any solver output a `sandbox.run` script wrote. Record each file's hash.
2. Order what is missing: the half and quarter timestep runs, the baseline, the extra seeds (`physics.run` with `items`, one call).
3. One `sandbox.run` (python) writes `out/numbers.json` (every quoted number with its source file and unit), the tables as CSV, and the figures as SVG or PDF with matplotlib on Agg.
4. Build the report with `report.build`: `doc` (title, sections whose text writes every number as `{{name}}`, figures with captions, tables of number names), `numbers` (the named numbers with unit, interval, digits and source) and `figures`. It refuses a name the numbers file lacks, compiles with Typst and writes `report.json` with every number's sections and the numbers never cited. Write Typst by hand (`typst.compile`) or HTML (`web.pdf`) only for a layout `report.build` does not make; the text still holds no literal result. Grid convergence (half and quarter steps) comes from `measure.convergence` as named numbers.
5. Diagrams of the setup: `graphviz.render` or `mermaid.render`; a picture of the model: `model.preview` or the verification frames of `physics.measure {frames}`.
6. Check: a second `sandbox.run` extracts the PDF text (`pdftotext` or Typst's own query) and compares every number with `numbers.json`; `measure.layout` for clipped text on a page image.
7. Keep source, data and PDF as one world version, so the report belongs to the runs it read.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (every number in the text equals its source table; no clipped label; each claim cites a figure or a table) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (every page) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with engineering report with plots"}`; `docs_list {q: "what number passes for engineering report with plots"}`; `docs_list {q: "what should I do first on engineering report with plots"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/report.typ` · `src/make_plots.py` · `src/results/<tables as csv>` · `assets/<supplied drawings>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `typst.compile` on the report source `src/report.typ` as saved in the recipe; writes the report as PDF; seconds.
**Judge.** `measure.layout` on every page: 0 clipped or overlapping labels. A script recomputes every number in the text from `src/results/`: 100 percent equal. Read it once as the person who must sign it. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 one result table from a run — check: every number traces to the version that made it · 2 plots with units and axes — check: 0 clipped labels on every page · 3 method, assumptions and limits — check: each claim cites a figure or a table · 4 convergence and sensitivity appendix (lookup) — check: the answer changes by less than its tolerance · 5 review pass — check: recomputing from sources reproduces 100 percent of the numbers. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: plots from results. Not for a generator.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | success rate with interval, joint torque and tracking plots, dt halving |
| Wheeled and tracked robot | core | no lidar model, no navigation stack as an operation; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | trajectory, tracking error, wheel torque, odometry drift |
| Custom mechanism and hardware design | core | no assembly-with-joints output from `cad.build`; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | torque-speed envelope, joint loads, margin table against the spec |
| Rigid bodies and contact | core | no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | energy drift against dt (dt, dt/2, dt/4), penetration, contact force plots |
| Soft bodies and elastic solids | core | no volumetric FEM solver with material models; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | displacement and stress plots, mesh convergence, comparison with beam theory |
| Liquids | core | `particles.batch` is a water block on a ground plane: no obstacles, inflow or rigid coupling; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | front position and height plots, particle count study, mass balance |
| Smoke, gas and aerodynamics | core | no CFD solver as an operation (OpenFOAM, SU2, lattice Boltzmann); no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | mesh study with grid convergence index, residuals and a monitored coefficient, y+, comparison with a correlation |
| Heat and diffusion | core | no heat solver as an operation; a script with scipy works for simple shapes; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | temperature field, probe history, mesh and timestep study, energy balance |
| Structures under load | core | no FEA solver as an operation; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | mesh convergence at the hot spot, reactions equal loads, margin table, mode shapes |
| Molecules and particles | core | no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | energy conservation against timestep, radial distribution function, convergence in basis or cutoff |
| Dexterous hand | works | no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | finger joint tracking, contact force plots, drop rate |
| Bimanual and mobile manipulator | works | no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | success by stage, base path and arm torque plots |
| Humanoid | works | no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | tracking error, fall rate, joint torque and power plots |
| Quadruped and legged robot | works | no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | gait plots, foot contact timeline (contacts measure), cost of transport |
| Drone and aerial vehicle | works | no rotor aerodynamics or wind model as a sheet; thrust as actuators only; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | step responses of attitude and position loops, thrust saturation |
| Road vehicle and driving | works | no tyre model, road network or traffic; CARLA-class simulators are GPU-heavy; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | lateral error, steering and speed plots, lap time table (as a result, not a score) |
| Boat and underwater vehicle | works | no hydrodynamics: added mass, drag and buoyancy must be hand-written forces; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | 6-DOF response plots, thrust allocation table |
| Articulated objects and furniture | works | no articulated-object library (PartNet-Mobility class) in the asset store; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | joint force against opening angle, success by object |
| Soft and continuum robot | works | no soft-robot engine; MuJoCo flex and tendons only; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | tip trajectory against a constant-curvature model, convergence in element count |
| Cloth, rope and thin shells | works | cloth only through MuJoCo flex; no dedicated cloth solver or self-collision at scale; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | strain_max and strain_final_p95, drape against a reference, timestep study |
| Granular material and powders | works | no granular material in `particles.batch`; no discrete element engine; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | pile profile, flow rate against Beverloo, particle count study |
| Fracture and destruction | works | no fracture engine; Blender cell fracture is a film tool; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | crack path, load-displacement curve, mesh sensitivity stated |
| Waves, optics and fields | works | no wave or field solver as an operation; Meep is GPL (separate program); no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | dispersion or transmission plot, resolution study, energy balance |
| Orbits and many-body gravity | works | no N-body operation; REBOUND is GPL (separate program); no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | energy and momentum drift against integrator and step, orbit plots |
| Crowds, traffic and agents | works | `crowd.run` is social-force walking only: no vehicles, lanes or signals; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | fundamental diagram (flow against density), reached and stuck shares |
| Human body and biomechanics | works | no musculoskeletal model library or muscle sheet; no report operation: numbers, figures and PDF are assembled by hand; no convergence measure (Richardson, grid convergence index) | joint moments, muscle or actuator effort, comparison with gait data |

## Add complexity in this order

One result and one plot -> convergence table -> validation against an analytic case or a measurement ->
sensitivity (which input moves the answer most) -> uncertainty bands -> several load cases or designs in
one comparable table -> a rebuildable template that a sweep fills.

## Sub-kinds

| Sub-kind | What the reader checks first |
| --- | --- |
| Structural report | boundary conditions, mesh convergence at the hot spot, reactions balance, margin |
| Flow report | y+ and mesh study, residuals and a monitored quantity both flat, comparison with a correlation |
| Robot performance report | task, success rate with interval, failure classes with one frame each |
| Controller report | step response, overshoot, settling time, margins, saturation |
| System-identification report | fitted values with bounds, residual, hold-out trajectory |
| Lab report | method, raw data, analysis code, discussion of error |
| Design review pack | options table, the trade, the recommendation |

## How it is verified

Number check (zero mismatches), rebuild check (same figure bytes), convergence present with order,
balance residual stated, figure lint (axes, units, caption), and one reader question: "what decision does
page 1 let me make?" answered without turning a page.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `sandbox.run` (numpy, scipy, matplotlib), `typst.compile`, `web.pdf`, `graphviz.render`,
`mermaid.render`, `model.preview`, `physics.measure`, `measure.layout`, `manim.render` for an animated
appendix.

To add: papermill (BSD-3-Clause) to run a parameterised notebook as the report body; PyVista (MIT) for
off-screen field plots of meshes and volumes; SALib (MIT) for sensitivity indices; SciencePlots (MIT)
for journal styles; pint and uncertainties (BSD) for units and error propagation; meshio (MIT) to read
solver output; a small convergence-measuring operation (not built) (Richardson extrapolation and grid convergence index, our
own code, no dependency). ParaView is BSD and scriptable but large; PyVista covers the first need.

## Benchmarks that exercise this

- **FEABench**: a finite-element answer within tolerance of a target value, plus executability.
- **EngDesign**: an evaluation script and rubric per engineering design task.
- **Frontier-Eng**: frozen verifiers with feasibility limits; the report states the same limits.
- **SimBench (ChronoBench)**: a rule-based judge calibrated to experts for simulation scripts.
- **ControlHarbor**: feasibility under sampled conditions: the form of a robustness table.
- **PhySimCode**: re-run the code and compare with the source: the claim check for a report.

## Not available yet

No operation exists yet for these, which the text marks (not built): a convergence-measuring operation. Where a step
names one, take the route it gives for today, or say the step cannot be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.
