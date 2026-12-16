---
name: orbits-and-many-body-gravity
title: Orbits and many-body gravity
description: Bodies moving under gravity, from one satellite to a million stars. - **Two-body and mission geometry**: Kepler orbits, transfers, Lambert problems. - **Planetary system**: a few to a few hundred bodies over many orbits, resonances, stability. - **Earth satellites**: element sets propagated with SGP4, ground tracks, passes.
aliases: orbital mechanics, n-body simulation, planetary orbits, satellite trajectory, solar system simulation, gravity simulation, three-body problem, galaxy simulation, 轨道力学
---

# Orbits and many-body gravity

Bodies moving under gravity, from one satellite to a million stars. - **Two-body and mission geometry**: Kepler orbits, transfers, Lambert problems. - **Planetary system**: a few to a few hundred bodies over many orbits, resonances, stability. - **Earth satellites**: element sets propagated with SGP4, ground tracks, passes. - **Spacecraft with attitude**: a rigid body with wheels, thrusters and sensors. - **Collisionless many-body**: galaxies and clusters with softened gravity. - **Restricted three-body**: Lagrange points, halo orbits, gravity assists.

## Sub-kinds

### Two-body orbit and transfers

- **Route:** sandbox.run NumPy or hapsira.
- **Decides it:** mu, elements, burn sizes in m/s.
- **Check:** period and vis-viva speed.

### Few-body and chaotic systems

- **Route:** sandbox.run leapfrog; REBOUND as a separate program [proposed orbit.run].
- **Decides it:** step, softening, integrator.
- **Check:** energy and angular momentum; known periodic orbits.

### Satellite tracks from catalogue elements

- **Route:** sandbox.run with python-sgp4 and Skyfield.
- **Decides it:** element set, epoch, frame.
- **Check:** official verification vectors.

### Many-body clouds (galaxy toy models)

- **Route:** sandbox.run tree or direct sum on small N.
- **Decides it:** softening length, particle count, step.
- **Check:** energy drift, virial ratio near 1.

### Restricted three-body (Lagrange points, halo orbits)

- **Route:** sandbox.run in the rotating frame.
- **Decides it:** mass ratio, Jacobi constant.
- **Check:** Jacobi constant conserved; L1 distance against the series value.

## Representation

- State vectors (position, velocity) or orbital elements (a, e, i, node, argument of periapsis, anomaly), always
  with frame, epoch and unit set.
- Unit sets: SI; or AU, year, solar mass with G = 4 pi squared; or G = 1 for N-body.
- Element sets: TLE and OMM (TEME frame). Ephemerides: JPL SPK files (`de440s.bsp`, about 32 MB).
- Results: `rows.npz` style arrays (time, positions, velocities), REBOUND's simulation archive (restarts to the
  bit), CCSDS OEM for interchange.

## Engines

1. Today: none dedicated. A NumPy leapfrog or SciPy `solve_ivp` (DOP853) in `sandbox.run` handles tens of
   bodies.
3. Second: pykep (transfers), tudatpy (high fidelity), Basilisk (attitude), pytreegrav (large N).
4. Refused: Nyx (AGPL); use tudatpy or Orekit.

## Parameters

| Parameter | Typical value |
| --- | --- |
| G | 6.674e-11 m3 kg-1 s-2 |
| GM Sun, Earth | 1.327e20, 3.986e14 m3/s2 |
| AU; Earth radius | 1.495978707e11 m; 6,378 km |
| Symplectic step (WHFast) | at most 1/20 of the shortest orbital period |
| Adaptive high order (IAS15) | default tolerance; needed for close encounters |
| Low Earth orbit | 400 km altitude, 7.7 km/s, about 92 min |
| Geostationary radius | 42,164 km |
| Softening for N-body | mean spacing / 10 to / 50 |
| Barnes-Hut opening angle | 0.5 to 0.7 |

## Define the target first

- a conserved quantity (relative energy error under 1e-9; angular momentum to machine precision),
- a time or period (within 0.1 percent of Kepler's third law),
- a position against an ephemeris (planet within a stated number of kilometres after a stated time),
- a manoeuvre cost (delta-v within 1 percent of the analytic transfer),
- stability (no ejection or collision over N orbits).

## Build it

- **Few to a few thousand bodies**: `orbit.run` with a `render.orbit.v1` file (masses, positions, velocities,
  radii and impulsive `burns`); it steps a kick-drift-kick leapfrog and measures `energy_drift_rel`,
  `momentum_drift_rel`, separations, collisions, escapers and each body's period. Halve `dt` until the energy
  error and the periods stop changing. A Monte Carlo of injection errors is `count` rows with `jitter`; a film
  takes `export_row` (`out/cache/tracks.json`, scaled by `export_scale`) into previs.
- **Real solar system**: after Skyfield is packaged, read start states from the ephemeris at an epoch, integrate,
  compare with the ephemeris at the end.
- **Satellite**: after python-sgp4 is packaged, propagate a TLE and convert TEME to an Earth-fixed frame for a
  ground track.
- **Many particles**: after pytreegrav is packaged, leapfrog with tree forces; today direct sum to about 5,000
  particles.
- **Film or page**: see the two skills; a true-scale solar system is invisible, so any exaggeration of body size
  is stated on screen.

## Verify

- Conservation: energy and angular momentum; centre of mass does not drift.
- Analytic cases: circular orbit period 2 pi sqrt(a3/GM); Hohmann transfer from 300 km to geostationary costs
  about 3.9 km/s; escape speed sqrt(2) times circular speed; Sun-Earth L1 about 1.5 million km from Earth.
- Known solutions: the figure-eight three-body orbit (equal masses, G = 1) closes after period about 6.3259;
  Mercury's perihelion advances 43 arcseconds a century with the relativistic term.
- Convergence: halve the step; a symplectic method's energy error falls by four (second order).
- Real data: positions against a JPL ephemeris; SGP4 against the package's published test vectors.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Circular low Earth orbit at 400 km: period, speed and energy drift.

**Operation.** `sandbox.run`

**Set-up.** A NumPy leapfrog (kick-drift-kick) for one satellite around a fixed point-mass Earth, started at circular speed; period from successive crossings of the start direction.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"mu_km3_s2": 398600.4418, "radius_km": 6778.137, "step_s": 1.0, "orbits": 10}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| period | 5553.6 | s (92.56 min) | 0.1 % | T = 2 pi sqrt(r^3/mu) |
| speed | 7.6686 | km/s | 0.01 % | v = sqrt(mu/r) |
| relative energy drift over 10 orbits | 0 |  | below 1e-6, bounded and not growing | leapfrog is symplectic |

Also check: Number: period and speed inside tolerance; Shape: radius stays within 1e-4 of the start; energy error oscillates, no trend; Convergence: halving the step cuts the period error about fourfold (second order).

Note: Point-mass Earth only: no oblateness, no drag. Hand arithmetic for the expected values, shown in the verified sheet.

## Common failures

1. Explicit Euler: orbits spiral outward. Use a symplectic or high-order method.
2. Frame or unit mix (TEME against J2000; km against m; degrees against radians).
3. A close encounter with a fixed step: energy jumps. Switch to an adaptive method.
4. Not moving to the centre-of-mass frame: the system drifts out of view.
5. A TLE propagated weeks from its epoch and treated as exact.
6. Body sizes and distances drawn on one scale without saying which is exaggerated.
7. No softening in a large N-body run: hard binaries stall the step.

## For film

- **Output a film step reads:** NPZ `pos` [frame, body, xyz], `vel`, `mass`, `names`.
- **Units and axes:** km and km/s, or AU and days, named in `units`; inertial frame named in `frame` with `epoch`.
- **Time of each saved frame:** `t` array in seconds from epoch.
- **Domain size:** largest apoapsis; give `scale_km` for the scale bar.
- **Fields worth colouring:** speed, energy error, distance to primary. For each, the simulation step writes the global minimum and maximum and the 1 to 99 % range into `film_facts.json` [proposed], with the unit, so the legend is exact.
- **Trajectory export (proposed, one form for all particle systems):** `traj.npz` with `pos` [frame, particle, 3] float32, `t` [frame] seconds, `fps` (fixed), `units`, `box` if periodic, and `unwrapped: true`: positions are unwrapped across periodic boundaries so trails and displacement are right; a wrapped copy is derived, never the reverse.
- **Value image:** beside each colour frame save one float channel from the same camera (EXR, or NPY for 2D frames) holding the raw field value per pixel. Round trip: invert the colour map on the film frame and compare with the value image; pass when the mean error is under 2 % of the fixed range.

## Benchmarks

No catalogue entry exercises orbital dynamics. Requested: KSPDG (pursuit-evasion in orbit, scored by distance and fuel) and the SGP4 verification vectors as a pass or fail set; the Pythagorean and figure-eight three-body orbits as period checks.

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### K-Dense-AI/scientific-agents/scientific-agents/astrodynamicist/skills/astrodynamicist/SKILL.md (MIT)

**Teaches what we lack:** discipline for a proposed orbit.run (not available yet).
- Every state carries a frame, an epoch and a time scale; a number without them is refused.
- Choose the formulation by the job: direct integration of the Cartesian state for general forces, a mean-element model (SGP4) only for catalogue elements and only in its own frame.
- Checks: energy and angular momentum conserved in the two-body case; the known nodal drift from oblateness for a near-circular low orbit; closure of a Lambert solution on both ends.
- Record integrator, tolerances and seed; export an ephemeris file with metadata.
**Agent loop:** the checks are the verifier of orbit.run (not available yet); frame and epoch go into `film_facts.json` for the on-screen clock.
**Does not transfer:** orbit determination, covariance and mission-operations formats.

### K-Dense-AI/scientific-agent-skills/skills/astropy/SKILL.md (MIT)

**Teaches what we lack:** units, time and coordinates as objects rather than bare floats.
- Attach units on input; convert only at output. Use the time object for scale changes (UTC, TT, TDB) instead of adding seconds by hand.
- Transform between frames through the coordinate objects, never by hand-rolled rotation.
**Agent loop:** inside the `sandbox.run` program that prepares initial conditions for orbit.run (not available yet).
**Does not transfer:** FITS files, tables and cosmology sections; ephemeris downloads need network the worker does not have, so bundle the small built-in ephemeris.

## Not available yet

Operations this sheet names that Render Box does not have: orbit.run.

- To add first: REBOUND with REBOUNDx (GPL, its own interpreter), python-sgp4, Skyfield with a baked
   ephemeris, Astropy for units and frames.

## Not verified

- No published timing for REBOUND was read today.
- The figure-eight period and the Hohmann figure are recalled values.

## Sources

https://github.com/hannorein/rebound (`rebound/simulation.py`), https://github.com/brandon-rhodes/python-sgp4,
https://github.com/skyfielders/python-skyfield, https://github.com/tudat-team/tudatpy,
https://github.com/AVSLab/basilisk, https://www.reddit.com/r/astrophysics/comments/1yig4is/ (REBOUND use),
https://www.youtube.com/watch?v=_YbGWoUaZg0 (1.3 M views, gravity from scratch).
- https://github.com/K-Dense-AI/scientific-agents (guide read, MIT)
- https://github.com/K-Dense-AI/scientific-agent-skills (guide read, MIT)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/system.json` · check: `target.json` names the quantity, unit and tolerance, for example energy drifts under 1e-6 over 100 orbits · search: "orbits", "define the target", "orbit"
2. **Write the smallest model** · ops `orbit.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "orbits representation", "n-body"
3. **First test on trunk** · ops `orbit.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: a two-body orbit closes and its period matches Kepler's · search: "first test", "gravity"
4. **Lay out the parts** · ops `orbit.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `orbit.run` · world `world_branch {world_id, name}` per part: `bodies`, `perturbations`, `observers` · check: `bodies` writes `src/parts/bodies.json` (masses and starting states); `perturbations` writes `src/parts/perturbations.json` (drag, J2, thrust); `observers` writes `src/parts/observers.json` (frames and probes); each runs alone with trunk's settings and touches nothing else · search: "Kepler", "energy drift"
6. **Assemble by merge** · ops `orbit.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "integrator"
7. **Sweep on branches** · ops `orbit.run` · world `world_branch {world_id, name}` per value of integrator step (three halvings), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "integrator step"
8. **Verify** · ops `orbit.run`, `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "three-body"
9. **For film, then tag** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "orbits for film", "render cache"
### Assemble by merge
Merge bodies, then perturbations, then observers. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: starting states are the bodies branch's; a perturbation both changed is `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of integrator step; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
