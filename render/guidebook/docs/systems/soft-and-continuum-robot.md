---
name: soft-and-continuum-robot
title: Soft and continuum robot
description: A robot whose body bends continuously instead of turning at joints: silicone pneumatic fingers and grippers, tendon-driven continuum arms, catheters and concentric tubes, soft crawlers and swimmers, voxel-based evolved robots.
aliases: soft robot, continuum arm, tentacle robot, pneumatic actuator, cable-driven robot, soft gripper, Cosserat rod, trunk robot, 软体机器人
---

# Soft and continuum robot

A robot whose body bends continuously instead of turning at joints: silicone pneumatic fingers and grippers, tendon-driven continuum arms, catheters and concentric tubes, soft crawlers and swimmers, voxel-based evolved robots. Sub-kinds by actuation: pressure chambers, cables or tendons, shape-memory or dielectric elements, muscles along a rod.

## Sub-kinds

### Tendon or cable-driven backbone

- Solver: Cosserat rod with tendon loads (rod.run); constant-curvature formula as first answer.
- Decided by: tendon tension N, offset from the centreline m, bending stiffness E I.
- Check: tip angle = T d L / (E I) for one tendon, small load.

### Pneumatic chamber actuator

- Solver: volume finite elements with pressure on the chamber walls (softrobot.fem).
- Decided by: pressure kPa, wall thickness mm, hyperelastic law.
- Check: bend angle against pressure curve from a measured actuator; volume of the chamber.

### Soft gripper on an object

- Solver: finite elements with frictional contact, or MuJoCo flex fingers as film grade.
- Decided by: friction, finger modulus, closing force.
- Check: holding force against a pull test; no interpenetration.

### Swimmer or crawler (snake, worm, fish)

- Solver: rod with anisotropic friction or simple fluid drag.
- Decided by: friction ratio forward to sideways, muscle wave frequency Hz.
- Check: forward speed per cycle against the PyElastica snake case.

## Representation

Three representations, in rising cost: constant-curvature arcs (kinematics only); Cosserat rods (a centreline with bend, twist, shear, stretch); a tetrahedral FEM mesh with hyperelastic material and actuator constraints. Files: STL or STEP of the mould geometry, `.msh`/`.vtk` volume mesh, MJCF with `flexcomp` or `composite cable`, a PyElastica script, a SOFA Python scene. Material comes as a stress-strain curve or as Young's modulus and Poisson ratio.

## Engines

- **Today:** `physics.run`, `physics.control`, `physics.fit` with MuJoCo deformables written in MJCF (flex bodies, cable composites, tendons as actuators). Coarse but coupled to rigid robots and contact; `physics.fit` can tune stiffness and damping to a filmed bend. Plugin loading is not verified.
- **Today, for kinematics:** `sandbox.run` with NumPy for constant-curvature models and workspace plots.

Film grade means fast and plausible with no error bound. Engineering grade means SI units, a published validation and a convergence check. A report says which one produced each number.

## Parameters

**Slender soft arm as Cosserat rods** (one or more Cosserat rods: a centreline with a material frame, each element carrying bend, twist, shear and stretch stiffness).

| Parameter | Typical |
|---|---|
| Young's modulus, silicone (Ecoflex 00-30 to Dragon Skin 30) | 0.07 to 0.6 MPa |
| Poisson ratio | 0.48 to 0.5 |
| density | 1,070 kg/m3 |
| arm length / radius | 0.1 to 0.5 m / 5 to 20 mm |
| elements per rod | 20 to 100 |
| time step | 1e-5 to 1e-4 s (explicit) |
| damping constant | tuned; report it |

**Pneumatic or cable-driven soft actuator as FEM** (tetrahedral mesh of the soft body with hyperelastic material, plus actuators: cables as constraints along a path, chambers as pressure on inner surfaces).

| Parameter | Typical |
|---|---|
| material model | Neo-Hookean or Yeoh; small strain E 0.1 to 1 MPa |
| chamber pressure | 10 to 100 kPa |
| cable tension | 1 to 20 N |
| mesh size | 1 to 3 mm, 5k to 50k tetrahedra |
| time step | 0.01 s implicit |
| Rayleigh damping | mass 0.1, stiffness 0.01 to 0.1 |

**Constant-curvature continuum arm (kinematics)** (piecewise-constant-curvature kinematics: each section an arc with curvature, bending plane angle and length; no dynamics, or a lumped model).

| Parameter | Typical |
|---|---|
| sections | 2 to 4 |
| curvature range | 0 to 20 1/m |
| section length | 0.05 to 0.3 m |
| tendon offset from centre | 5 to 15 mm |

## Define the target first

Say which of these must be true and to what tolerance: tip position or bending angle for a given pressure or tendon pull (for example within 5% of arm length); blocked force at the tip in newtons; workspace volume; grasp holds an object of stated mass; natural frequency; a trajectory tracked within a stated error. Name the material and its source (datasheet, tensile test, or assumed).

## Build it

- **Single simulation study, Engineering report with plots:** target first, the smallest model that can answer it, one verification case from this sheet, then the real case; the report shows the check beside the result.
- **Parameter sweep and design optimisation:** freeze mesh and solver settings from a converged single study, then vary only the design parameters; one item per variant in a single call.
- **Validation against experiment or theory, System identification:** run the named benchmark below at three resolutions; fit only parameters the data can identify, and hold back one measurement to test the fit.
- **Hardware design check, Failure and stress test:** engineering-grade engine only; a film-grade solver may illustrate the answer, never produce it.
- **Explainer film, Interactive demo, Game or toy prototype:** a film-grade solver is allowed and usually right; label the picture as an illustration unless it replays an engineering result.
- **Scene and task environment, Reinforcement or imitation learning, Demonstration generation:** speed and stability matter more than accuracy; use the engine coupled to the robot (MuJoCo flex, Newton) and randomise the material parameters over the ranges in this sheet.

Order of complexity inside any route: geometry and units, one material, gravity or the single load, boundary conditions, then contact, then coupling to another physics, then a sweep.

## Verify

- **Slender soft arm as Cosserat rods** (engine: PyElastica (to add as rod.run); today a chain of bodies with a MuJoCo cable composite in physics.run). Cantilever under a tip load against the elastica solution: at P L^2/(E I) = 1 the tip drops 0.3017 L and shortens 0.0564 L (Mattiasson 1981); halve the element size and the step and show the tip moves under 1%; energy balance without damping.
- **Pneumatic or cable-driven soft actuator as FEM** (engine: SOFA with the SoftRobots plugin (to add as softrobot.fem); MuJoCo flexcomp with tendons in physics.run for a coarse version today). Bending angle against pressure for a PneuNet-style finger compared with a published or measured curve; mesh refinement until the tip position changes under 2%; volume change of the solid under 1% for a near-incompressible material.
- **Constant-curvature continuum arm (kinematics)** (engine: Plain NumPy in sandbox.run today; fits controllers and quick workspace studies). Closed form: tip of one section at (1 - cos(kL))/k and sin(kL)/k; compare with the rod model under gravity and state where the constant-curvature assumption breaks (tip error above 5% of length).

Every result carries: the conserved quantity it checked, one benchmark from the list above run with the same settings, and a second resolution.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Sag of a horizontal silicone rod clamped at one end.

**Operation.** `physics.run` (MJCF cable of 30 segments; if the hosted build lacks the elasticity plugin, `sandbox.run` with a NumPy discrete rod)

**Set-up.** One MJCF file: a rod 0.15 m long, radius 5 mm, clamped at the root, gravity on, damped to rest.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"length_m": 0.15, "radius_m": 0.005, "young_Pa": 10000000.0, "density_kg_m3": 1000, "gravity_m_s2": 9.81, "segments": 30, "settle_time_s": 5}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| tip sag | 9.93 | mm | 3 % | Euler-Bernoulli, delta = w L^4 / (8 E I); w = rho g pi r^2 = 0.7705 N/m, I = pi r^4 / 4 = 4.909e-10 m^4 |

Also check: rest shape reached: tip speed under 1 mm/s; sag halves when E doubles (within 3 %); sag changes under 2 % from 30 to 60 segments.

## Common failures

- Using a linear material for silicone strained past 20 to 30%: the bend comes out too stiff or too soft. Use Neo-Hookean or Yeoh and fit to the datasheet's 100% modulus.
- Volumetric locking: near-incompressible material on linear tetrahedra barely moves. Use a mixed or higher-order element, or check against a refined mesh.
- Explicit rod integrators blow up when the step exceeds the bending-wave limit; the step scales with element length squared.
- Constant-curvature models used under load or contact, where curvature is not constant.
- Damping tuned until the motion 'looks right' and then reported as a prediction. Report damping as a fitted number.
- Gravity and the actuator's own weight left out of a hanging arm.

## For film

Export the centreline and radius per frame (one array per rod) or the deformed surface as an Alembic or per-frame point cache with fixed vertex order, metres, z up, at 24 or 30 fps. Actuation curves go out as a table so sound and titles can follow them.

## Benchmarks

- **SoftZoo** (2023; code MIT). Engine: Taichi (differentiable MPM). Success check: locomotion reward (speed, turning, tracking) softzoo/envs/*.
- **Evolution Gym** (2021; code MIT). Engine: own 2D mass-spring soft-body simulator. Success check: task reward (distance, height, carried object).
- **LapGym (sofa_env)** (2023; code MIT). Engine: SOFA (FEM). Success check: task predicates on FEM state (tissue retracted, thread passed).
- **AccelNet Surgical Robotics Challenge** (2021; code no SPDX licence detected by GitHub). Engine: AMBF (Bullet soft/rigid). Success check: evaluation scripts on needle pose/insertion-exit error.

What these measure against this sheet: most score a goal shape or a task flag (distance of particles or vertices to a target), not a physical quantity. A system test here still needs the reference cases in "How to verify".

## Not available yet

Operations this sheet names that Render Box does not have: rod.run, softrobot.fem.

- **To add (engineering):** PyElastica as rod.run (not available yet) for slender arms; SOFA with the SoftRobots plugin as softrobot.fem (not available yet) for chambered and cable-driven bodies; FEBio for accurate hyperelastic material fits.
- **To add (learning and design):** Evolution Gym for 2D co-design benchmarks; Newton for GPU-parallel soft bodies beside robots.

Toolkits to add or widen (declared licence as read):

| Toolkit | Grade | Method | Licence | Machine |
| --- | --- | --- | --- | --- |
| MuJoCo deformables (flex, flexcomp, cable) | both | FEM-like flex elements with constraint contact; cables as chained bodies with elasticity plugin | Apache-2.0 | cpu |
| Newton (solvers: implicit MPM, VBD, XPBD, Style3D, MuJoCo) | both | VBD, XPBD, implicit MPM, Featherstone, MuJoCo Warp | Apache-2.0 | l4 |
| PyElastica | engineering | discrete Cosserat rods, explicit symplectic integration | MIT | cpu |
| SOFA + SoftRobots plugin | engineering | implicit co-rotational and hyperelastic FEM, constraint actuators | LGPL-2.1 (SOFA), LGPL-3.0 (SoftRobots); SoftRobots.Inverse i | cpu |
| Evolution Gym | both | 2D mass-spring voxels | MIT | cpu |

## Not verified

- Whether the hosted MuJoCo loads the elasticity plugins (cable) and whether `physics.batch` accepts flex bodies.
- The silicone moduli are datasheet-order values recalled, not re-read today.
- SoftRobots.Inverse (inverse control) is not part of the open plugin; only the forward plugin was read.
- The elastica reference numbers (0.3017 L, 0.0564 L) are from Mattiasson 1981 as recalled; re-check before they gate anything.

## Sources

- https://github.com/GazzolaLab/PyElastica
- https://github.com/SofaDefrost/SoftRobots
- https://github.com/google-deepmind/mujoco
- https://github.com/newton-physics/newton
- https://github.com/sofa-framework/sofa
- https://www.cosseratrods.org

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/robot.py` · check: `target.json` names the quantity, unit and tolerance, for example the tip reaches the target within 5 mm under pressure · search: "soft robot", "define the target", "soft robot"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "soft robot representation", "continuum robot"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the body bends the way the pressure says and returns at rest · search: "first test", "cable driven"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `body`, `actuation`, `load` · check: `body` writes `src/parts/body.py` (segments and stiffness); `actuation` writes `src/parts/actuation.py` (chambers or cables); `load` writes `src/parts/load.py` (tip load and contact); each runs alone with trunk's settings and touches nothing else · search: "pneumatic", "bending"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "tip position"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of segment stiffness (three values from Parameters above), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "segment stiffness"
8. **Verify** · ops `physics.fit`, `physics.control` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "Cosserat"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "soft robot for film", "render cache"
### Assemble by merge
Merge body, then actuation, then load. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: stiffness is the body branch's; pressure limits the actuation branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of segment stiffness; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
