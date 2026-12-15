---
name: waves-optics-and-fields
title: Waves, optics and fields
description: A quantity spread over space that propagates, interferes or settles. - **Wave on a grid**: sound, light or water waves solved in time (FDTD, finite differences). - **Ray optics**: light as rays through lenses and mirrors (lens design, spot diagrams). - **Physical optics**: diffraction and interference by Fourier propagation.
aliases: wave equation, ray optics, lens simulation, electromagnetic field, acoustics simulation, interference pattern, diffraction, standing wave, FDTD, 波动光学
---

# Waves, optics and fields

A quantity spread over space that propagates, interferes or settles. - **Wave on a grid**: sound, light or water waves solved in time (FDTD, finite differences). - **Ray optics**: light as rays through lenses and mirrors (lens design, spot diagrams). - **Physical optics**: diffraction and interference by Fourier propagation. - **Thin films and scattering**: closed-form multilayer and sphere solutions. - **Room acoustics**: impulse responses and reverberation. - **Static fields**: electrostatics, magnetostatics, potential problems. - **Quantum wavefunctions**: Schrodinger equation in 1D and 2D. - **Plasma**: particles and fields together (named; no route).

## Sub-kinds

### Scalar waves on a grid (string, membrane, ripple tank)

- **Route:** sandbox.run NumPy leapfrog; wave.run engine pde [proposed].
- **Decides it:** c dt/dx <= 0.5 to 0.7, 10 or more cells per wavelength.
- **Check:** period 2L/c, energy constant.

### Geometric optics and lenses

- **Route:** sandbox.run with Optiland; wave.run engine lens [proposed].
- **Decides it:** surfaces, radii and thickness in mm, wavelengths in micrometres.
- **Check:** focal length and image distance against the thin-lens formula.

### Wave optics (diffraction, interference)

- **Route:** sandbox.run FFT propagation.
- **Decides it:** wavelength, aperture, sampling under the Nyquist limit.
- **Check:** fringe spacing lambda L / d.

### Room acoustics

- **Route:** sandbox.run with pyroomacoustics; wave.run engine room [proposed].
- **Decides it:** room size in m, absorption per wall, image-source order.
- **Check:** reverberation time against Sabine or Eyring.

### Full electromagnetic fields

- **Route:** Meep as a separate program [proposed].
- **Decides it:** resolution in pixels per wavelength, absorbing layers.
- **Check:** Mie scattering or a waveguide mode against theory.

### Quantum wave packets

- **Route:** sandbox.run split-step FFT or QuTiP.
- **Decides it:** hbar, mass, dx, dt.
- **Check:** norm conserved, packet spreading against the formula.

## Representation

- Grid fields: arrays with spacing `dx` and step `dt` (NPZ, HDF5, VTK image data). Record `dx`, `dt` and units in
  the file, not in a comment.
- Geometry: material regions as shapes or a permittivity or sound-speed array; boundaries (absorbing, periodic,
  reflecting).
- Lens prescription: ordered surfaces with radius, thickness, glass, semi-diameter; wavelengths; fields. Zemax
  `.zmx` is the common exchange file.
- Rooms: a box or polygon with absorption per wall, source and microphone positions; impulse response as WAV.

## Engines

1. Today: none dedicated. `sandbox.run` runs a NumPy finite-difference or FFT script; `glsl.render` draws a
   closed-form field (single pass, no stored state); `manim.render` draws curves.
4. Refused: Tidy3D (paid solver), diffractsim (modified licence).

## Parameters

| Parameter | Typical value |
| --- | --- |
| Grid cells per shortest wavelength | 10 minimum, 20 for numbers you will quote |
| Courant number | 0.5 (stable limit 1/sqrt(dimensions)) |
| Absorbing layer thickness | about one wavelength |
| Visible wavelengths | 400 to 700 nm; design lines 486, 588, 656 nm |
| Refractive index | air 1.0003, water 1.333, crown glass 1.517, diamond 2.42 |
| Speed of sound in air | 343 m/s at 20 C |
| Room absorption coefficient | 0.1 to 0.4 furnished, 0.02 bare concrete |
| Audio sample rate | 48 kHz |
| Permittivity and permeability of vacuum | 8.854e-12 F/m, 1.2566e-6 H/m |

## Define the target first

- a frequency (a cavity mode, a resonance) with a tolerance,
- a fraction (reflectance, transmittance, coupling efficiency),
- a size (focal length, spot RMS radius, beam waist),
- a time (RT60, arrival delay),
- a pattern position (fringe spacing, first dark ring).

## Build it

- **1D or 2D wave**: `sandbox.run` with a leapfrog scheme, save every nth field as NPZ with `dx`, `dt`.
- **Diffraction pattern**: `sandbox.run` with an FFT of the aperture; scale axes by lambda L / (N dx).
- **Thin film**: closed form in `sandbox.run` (transfer matrix) until tmm is packaged.
- **Lens**: after Optiland is packaged, build the surface list, trace, read spot and focal length.
- **Room**: after Pyroomacoustics is packaged, build a shoebox, compute the impulse response, measure RT60.
- **Film**: fields to frames (see the explainer skill); a closed-form interference pattern can be a
  `glsl.render` shader with physical lengths passed as constants.

## Verify

- Conservation: total energy in a lossless closed domain stays constant; power through a closed surface
  balances.
- Analytic cases: Fresnel reflectance 4.0 percent for n 1.5 at normal incidence; Brewster angle 56.3 degrees
  for n 1.5; Airy first zero at 1.22 lambda/D; double-slit fringe spacing lambda L/d; quarter-wave coating
  minimum; Sabine RT60 = 0.161 V/A; Mie efficiencies from miepython; hydrogen ground state -13.6 eV;
  infinite-well levels proportional to n squared.
- Convergence: halve `dx`, the answer moves by less than the tolerance.
- Boundary check: reflection from the absorbing layer below about -40 dB.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Standing wave on a string, double-slit fringe spacing, thin-lens image.

**Operation.** `sandbox.run`

**Set-up.** A NumPy script: 1D wave equation u_tt = c^2 u_xx, leapfrog, fixed ends, first sine mode as start, period measured from zero crossings at the midpoint; then two arithmetic checks of formulas the optics route uses.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"c_m_s": 1.0, "length_m": 1.0, "cells": 200, "courant": 0.5, "run_time_s": 10, "wavelength_m": 5e-07, "slit_separation_m": 0.0001, "screen_distance_m": 1.0, "focal_length_mm": 100, "object_distance_mm": 300}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| fundamental period | 2.0 | s | 0.5 % | T = 2L/c |
| fringe spacing | 5.0 | mm | 1 % from a Fraunhofer FFT of two slits; arithmetic for the formula | lambda L / d |
| image distance and magnification | [150.0, -0.5] | mm, ratio | arithmetic; 1 % from a paraxial ray trace | 1/f = 1/s + 1/s' |

Also check: Number: period, spacing and image distance inside tolerance; Shape: energy of the string constant within 1 % over 5 periods; Convergence: 400 cells moves the period by less than a quarter of the 200-cell error.

Note: sandbox.run parameter names for the script and inputs are as its schema gives them; not quoted here.

## Common failures

1. Too few cells per wavelength: the wave travels at the wrong speed (numerical dispersion).
2. Unstable step: Courant number above the limit, the field explodes.
3. Reflections from the domain edge read as physics.
4. Colour autoscaled per frame hides decay; a rainbow map invents fringes.
5. Phase drawn with a sequential map (use a cyclic one).
6. Intensity and amplitude confused (a factor of two in decibels, a square in contrast).
7. A lens traced at one wavelength called achromatic.

## Scalar field export for legends

Every saved scalar field carries, in the NPZ and in `film_facts.json` [proposed]: `name`, `unit`, `min`, `max`, `p01`, `p99`, the grid spacing and the time array. The film's colour range is chosen once from these and never per frame.

## For film

- **Output a film step reads:** NPZ with one array per saved field, [frame, y, x] or [frame, z, y, x].
- **Units and axes:** SI units named per field; x right, y up, z towards camera unless stated; `dx`, `dt` scalars.
- **Time of each saved frame:** `t` array in seconds, one entry per saved frame.
- **Domain size:** `extent` [x0, x1, y0, y1] in metres.
- **Fields worth colouring:** field amplitude, intensity, phase (cyclic map). For each, the simulation step writes the global minimum and maximum and the 1 to 99 % range into `film_facts.json` [proposed], with the unit, so the legend is exact.
- **Trajectory export (proposed, one form for all particle systems):** `traj.npz` with `pos` [frame, particle, 3] float32, `t` [frame] seconds, `fps` (fixed), `units`, `box` if periodic, and `unwrapped: true`: positions are unwrapped across periodic boundaries so trails and displacement are right; a wrapped copy is derived, never the reverse.
- **Value image:** beside each colour frame save one float channel from the same camera (EXR, or NPY for 2D frames) holding the raw field value per pixel. Round trip: invert the colour map on the film frame and compare with the value image; pass when the mean error is under 2 % of the fixed range.

## Benchmarks

**SoundSpaces (AudioNav)**: an agent walks to a sounding object; success is stopping at the goal (SPL, SNA), so it exercises room acoustics as a sensor, not the field itself. **VRX** has an acoustic pinger task scored by its plugin. Nothing in the catalogue checks an optical or wave field against theory. Requested: PDEBench and The Well for wave and reaction-diffusion fields; an "engine acceptance" set of closed forms (double slit, thin lens, Sabine time).

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### K-Dense-AI/scientific-agents/scientific-agents/acoustics-physicist/skills/acoustics-physicist/SKILL.md (MIT)

**Teaches what we lack:** choosing the regime before choosing the solver.
- Compare wavelength with the size of the room or object first: much smaller means rays and image sources (pyroomacoustics), comparable means a wave solver.
- A wave solver needs a stated number of points per wavelength at the highest frequency; report it.
- Test against a closed form on a simple shape (rigid box modes, free-field Green function) before the real geometry.
- Absorption is bounded by energy conservation; a value above one means a set-up error.
**Agent loop:** first step of proposed wave.run (not available yet) (engine `room` or `pde`), then the analytic test in the verifier.
**Does not transfer:** microphone, cable and tube-measurement practice.

### K-Dense-AI/scientific-agents/scientific-agents/optical-physicist/skills/optical-physicist/SKILL.md (MIT)

**Teaches what we lack:** what an optics picture is allowed to show.
- A detector, and so a film frame, shows intensity, the squared field magnitude; phase is shown only as a labelled false-colour map.
- Coherence decides whether fringes appear; state source bandwidth and size before drawing any.
- Use a dispersion formula only inside its wavelength range.
- Polarisation results must stay physically valid (no negative intensities after a chain of elements).
**Agent loop:** planning for wave.run (not available yet) (engine `lens` or `pde`) and the caption rules of the explainer row.
**Does not transfer:** laboratory alignment, detector linearity and crystal tables.

### nicksonthc/ghibli-threejs/skills/threejs-webgl-wake-simulation/SKILL.md (MIT)

**Teaches what we lack:** a dispersive water surface in a browser shader, with a number to check.
- State in two half-float textures (height, previous height); fixed 60 Hz sub-steps, at most four a frame.
- A plain wave equation gives one shock line; convolving height with a small kernel whose response equals the wavenumber gives deep-water dispersion (frequency squared equals g times k).
- Check the kernel's response stays positive at every wavenumber or that mode grows; add slight damping and a sponge at the edges.
- Scale check: transverse wavelength is 2 pi v squared over g (about 1.4 m at 1.5 m/s).
**Agent loop:** page built, then `interactive.play` steps it and asserts the wavelength from `getState`.
**Does not transfer:** half-float render targets are unproven on our software WebGL; try `glsl.render` single pass first.

## Not available yet

Operations this sheet names that Render Box does not have: wave.run.

- To add first: py-pde (equation as a string), Optiland (lens design), Pyroomacoustics (rooms), tmm and
   miepython (exact solutions), POPPY (diffraction), magpylib (magnets).
- To add as a separate program: Meep (GPL) for electromagnetic FDTD.

## Not verified

- Meep's packaging in a no-internet image (conda `pymeep`); no timing was found today.
- Whether SwiftShader in `interactive.play` supports the float render targets a WebGL field solver needs.

## Sources

https://github.com/NanoComp/meep (`python/simulation.py`), https://github.com/optiland/optiland
(`optiland/optic/optic.py`), https://github.com/LCAV/pyroomacoustics (`pyroomacoustics/room.py`),
https://github.com/zwicker-group/py-pde, https://github.com/Pecnut/visual-pde,
https://github.com/nilsberglund-orleans/YouTube-simulations.
- https://github.com/K-Dense-AI/scientific-agents (guide read, MIT)
- https://github.com/nicksonthc/ghibli-threejs (guide read, MIT)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/field.py` · check: `target.json` names the quantity, unit and tolerance, for example the slit pattern's fringe spacing matches theory within 1 percent · search: "waves and fields", "define the target", "wave simulation"
2. **Write the smallest model** · ops `sandbox.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "waves and fields representation", "diffraction"
3. **First test on trunk** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: a plane wave crosses the domain with no reflection off the boundary · search: "first test", "interference"
4. **Lay out the parts** · ops `sandbox.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `sandbox.run` · world `world_branch {world_id, name}` per part: `domain`, `sources`, `objects` · check: `domain` writes `src/parts/domain.py` (grid and absorbing boundaries); `sources` writes `src/parts/sources.py` (emitters and frequencies); `objects` writes `src/parts/objects.py` (slits, lenses and media); each runs alone with trunk's settings and touches nothing else · search: "optics", "field"
6. **Assemble by merge** · ops `sandbox.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "absorbing boundary"
7. **Sweep on branches** · ops `sandbox.run` · world `world_branch {world_id, name}` per value of grid points per wavelength (10, 20, 40), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "grid points per wavelength"
8. **Verify** · ops `waves.solve`, `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "wavelength"
9. **For film, then tag** · ops `manim.render`, `glsl.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "waves and fields for film", "render cache"
### Assemble by merge
Merge domain, then sources, then objects. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: grid spacing is trunk's; a wavelength both changed is `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of grid points per wavelength; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
