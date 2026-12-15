# flow.lbm

Render Box operation · `op:flow.lbm`

Simulates incompressible 2D or 3D flow through a channel or duct past obstacles by the lattice Boltzmann method (D2Q9 or D3Q19, BGK; NumPy on CPU): a wind-tunnel or water-channel study, a wake, a drag number.

- Source: ops.py (OPS['flow.lbm'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: flow.lbm, 格子玻尔兹曼流体模拟

## Guidance

Simulates incompressible 2D or 3D flow through a channel or duct past obstacles by the lattice Boltzmann method (D2Q9 or D3Q19, BGK; NumPy on CPU): a wind-tunnel or water-channel study, a wake, a drag number. size [nx, ny, nz] runs 3D: a duct whose four long sides are no-slip walls, the inflow set to its equilibrium, the outflow held at density 1, obstacles from 3D shapes (box, sphere, cylinder, extrude) in cell units, the reference length the obstacles' height in z, drag on their frontal area, flow.npz with uz, pictures and frames on the middle z plane. size [nx, ny] is 2D: cells 8 to 4,000 each, at most 2,000,000; domain is an optional .json {"shapes": [...]} of rect, circle and polygon obstacles in cell units (mesh.volume's 2D shapes). Uniform inflow (lattice units, default 0.05, at most 0.2) enters on the left, a zero-gradient outflow leaves on the right, the top and bottom rows are no-slip walls. reynolds (default 100) sets the viscosity with the obstacles' height as the length (the channel's without one); steps defaults to 4,000. Writes out/flow.npz (ux, uy, rho, solid), out/forces.json (force history, last-quarter means, drag and lift coefficients), out/field.png (speed, scalar bar), out/vorticity.png, with frames (0 to 600; frames times cells at most 50,000,000) out/frames/frame_0000.png... (vorticity at equal intervals in one colour range, for ffmpeg.run), and out/metrics.json: blockers finite and stable (tau above 0.5; a tau too near it is refused UNSTABLE before the run); warnings mach (peak speed under 0.3 of the lattice sound speed) and steady (the field moved at most tolerance, default 0.001, over the last tenth of the steps). Control, 2D and 3D: schedule is a timed inflow, flat pairs [step, speed, ...] read piecewise linear and held past its ends (a gust, a ramp, a pulsed inlet; inflow then defaults to its peak and sets the viscosity and the coefficients); domain's "jets" (at most 8) are blowing or suction slots on a body, each {shape, velocity [ux, uy(, uz)] of magnitude at most 0.2, and a schedule [[step, scale], ...] in [-1, 1] or a control law {signal: lift or drag, gain, integral, target, limit}}: e is the coefficient less target each step and scale = clip(-gain e - integral sum(e), -limit, limit), so a controller acts inside the flow; the sign of a gain follows the jet (try a constant scale first). control "policy" hands the jet to policy (your policy.py: act(obs) returns one number in [-1, 1] a policy jet), asked every act_every steps (default 10) with obs {step, drag, lift, scales}. The body's force counts what the jets carry away; forces.json writes inflow and jet scales in its history. Turbulent and large runs, 3D: turbulence smagorinsky adds the Smagorinsky large-eddy model (constant smagorinsky, default 0.17), so a drone, a car or a hull at flight or road Reynolds number (reynolds up to 10,000,000) runs stably; no wall model, so pressure drag behind sharp edges is resolved and smooth-skin friction is not. device gpu runs the lattice in CuPy with the GPU image's CUDA device in single precision, up to 24,000,000 cells and 400,000,000,000 cell steps (refused GPU_UNAVAILABLE without one); jets and policies stay on CPU. walls curved (3D, obstacle shapes, no jets) replaces the staircase bounce-back on the obstacles with Bouzidi interpolated bounce-back at the shapes' true surface, for spheres, noses and other rounded bodies. metrics.json names device, turbulence, walls, seconds and lattice_updates_per_second. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for 2D/3D channel flow past obstacles, drag. Not for free-surface liquids: use particles.cpu.

## Choice

- Best for: 2D/3D channel flow past obstacles, drag
- Not for: free-surface liquids
- Instead: `particles.cpu`
- Costs: cpu on cpu, start 45.0 s, 20.0 s per call (estimate)
- Limits: cells 8 to 4,000 each, at most 2,000,000; 05, at most 0; frames times cells at most 50,000,000) out/frames/frame_0000; wall 3600 s
- Evidence (best_for, row): ops.py OPS['flow.lbm'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: 4,000 steps of 240 x 80 cells past a cylinder in about 8 s; the cost is steps times cells
- Evidence (limits, row): ops.py OPS['flow.lbm'] params and guidance
- Evidence (instead, row): ops.py OPS['particles.cpu'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row flow.lbm: writes out/forces.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row flow.lbm: writes out/field.png
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row flow.lbm: its guidance names numpy

## Linked from

- [render-box-geometry-clean-up-meshing-and-case-setup](../skill/render-box-geometry-clean-up-meshing-and-case-setup.md) (`skill:render-box-geometry-clean-up-meshing-and-case-setup`) uses this
- [render-box-solver-or-simulator-written-from-scratch](../skill/render-box-solver-or-simulator-written-from-scratch.md) (`skill:render-box-solver-or-simulator-written-from-scratch`) uses this
- [Smoke, gas and aerodynamics](../system/smoke-gas-and-aerodynamics.md) (`system:smoke-gas-and-aerodynamics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Krüger et al., The Lattice Boltzmann Method: Principles and Practice (2017)](https://doi.org/10.1007/978-3-319-44649-3) · Reviewed 2026-12-14 · flow.lbm streams and collides D2Q9 populations with the BGK operator, bounces back at walls and obstacles, and measures obstacle forces by momentum exchange.
  **Limit** · BGK collision is stable only for tau above 0.5 and becomes inaccurate as tau nears it; the method is weakly compressible, so keep the peak Mach number low (the worker warns at 0.3 of the lattice sound speed). 2D only.
- [Zou and He, On pressure and velocity boundary conditions for the lattice Boltzmann BGK model (1997)](https://doi.org/10.1063/1.869307) · Reviewed 2026-12-14 · flow.lbm sets a uniform inflow on the left column with this velocity condition.
  **Limit** · The condition fixes the velocity at the inlet column; the density there adjusts and pressure waves leave through the zero-gradient outlet only approximately.
