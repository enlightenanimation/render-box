# particles.batch

Render Box operation · `op:particles.batch`

Steps many copies (rows) of a block of fluid particles at once on a GPU and samples their positions: splashes, pours and dam breaks to choose from or to drive a render.

- Source: ops.py (OPS['particles.batch'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: fluid simulation, particle dynamics, particles.batch, 流体模拟
- 'fluid simulation' also names, in rank order: `system:liquids`, `op:particles.cpu`

## Guidance

Steps many copies (rows) of a block of fluid particles at once on a GPU and samples their positions: splashes, pours and dam breaks to choose from or to drive a render. engine mpm (default): Newton's implicit MPM (Apache-2.0), water, metres and seconds, z up, a ground plane, every row a separate world, dt default 1/120 s, spacing default 0.025 m, voxel_size default twice the spacing, viscosity default 0. engine sph: Warp's SPH example kernels (Apache-2.0) in the example's own units, y up, in a box, spacing default 0.8. block is the particles a side (three counts, default 25 20 20 = 10,000), height lifts the block, velocity (three numbers) starts it moving, jitter (0 to 1 of the spacing, default 0.25) and seed shake each row's start so rows differ. count rows (up to 256), steps (up to 20,000) and stride (default steps/20). At most 4,000,000 particles a call. Writes out/rows.npz (row_id, t, positions as [row, sample, particle, xyz] float32, final_velocities, diverged), out/measures.json (centre of mass, highest particle, spread, share below the floor a row) and out/report.json (state_hash, output_hash, cache). A call that compiled kernels writes out/kernel_cache.tar: name it as kernel_cache next time. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for many fluid particle blocks at once on a GPU. Not for one 2D scene judged: use particles.cpu.

## Choice

- Best for: many fluid particle blocks at once on a GPU
- Not for: one 2D scene judged
- Instead: `particles.cpu`
- Costs: cpu on g4, l4, start 45.0 s, 10.0 s per call (estimate), 8.0 GiB VRAM
- Limits: count rows (up to 256), steps (up to 20,000) and stride (default steps/20); At most 4,000,000 particles a call; wall 900 s
- Evidence (best_for, row): ops.py OPS['particles.batch'] guidance
- Evidence (costs, estimate): estimate from G4 measurements of the same engines, 8 Dec 2026, 10,000 particles a row: Newton's implicit MPM 2.1 / 2.9 / 6.6 s a simulated second at 1 / 10 / 10
- Evidence (limits, row): ops.py OPS['particles.batch'] params and guidance
- Evidence (instead, row): ops.py OPS['particles.cpu'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row particles.batch: writes out/measures.json
- uses [Newton](../tool/newton-physics.md) (`tool:newton-physics`): ops.py row particles.batch: its guidance runs Newton: "…engine mpm (default): Newton's implicit MPM (Apache-2.0), water, metres and seconds, z up, a ground plane, e…"

## Linked from

- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-game-vfx-and-particle-effect](../skill/render-box-game-vfx-and-particle-effect.md) (`skill:render-box-game-vfx-and-particle-effect`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-solver-or-simulator-written-from-scratch](../skill/render-box-solver-or-simulator-written-from-scratch.md) (`skill:render-box-solver-or-simulator-written-from-scratch`) uses this
- [render-box-system-identification-and-parameter-fitting](../skill/render-box-system-identification-and-parameter-fitting.md) (`skill:render-box-system-identification-and-parameter-fitting`) uses this
- [render-box-validation-against-experiment-or-theory](../skill/render-box-validation-against-experiment-or-theory.md) (`skill:render-box-validation-against-experiment-or-theory`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Product splash](../style/glass-and-liquid-gloss--product-splash.md) (`style:glass-and-liquid-gloss/product-splash`) uses this
- [Cloth, rope and thin shells](../system/cloth-rope-and-thin-shells.md) (`system:cloth-rope-and-thin-shells`) uses this
- [Granular material and powders](../system/granular-material-and-powders.md) (`system:granular-material-and-powders`) uses this
- [Liquids](../system/liquids.md) (`system:liquids`) uses this
- [Soft bodies, elastic solids and soft robots](../system/soft-bodies-elastic-solids-and-soft-robots.md) (`system:soft-bodies-elastic-solids-and-soft-robots`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Sequential dam-break experiment and SPH comparison](https://www.mdpi.com/2077-1312/8/11/905) · Reviewed 2026-12-12 · For particles.batch, compare simulated and filmed fronts at matched release times and scales. Newton MPM uses metres and seconds with Z up. Warp SPH uses example units with Y up.
  **Limit** · Calibrate length and time and align the axes first. The study uses a different channel and sequential releases. Collect footage for the actual geometry.
- [Newton SolverImplicitMPM API](https://newton-physics.github.io/newton/latest/api/_generated/newton.solvers.SolverImplicitMPM.html) · Reviewed 2026-12-12 · particles.batch with engine mpm uses Newton’s implicit material-point solver with separate worlds. Record spacing, voxel_size, dt, max_iterations and viscosity when comparing runs.
  **Limit** · This path uses metres and seconds. Particle counts, grid resolution and solver iterations jointly affect convergence. The alternative SPH engine has different units.
- [NVIDIA Warp SPH example kernels](https://raw.githubusercontent.com/NVIDIA/warp/main/warp/examples/core/example_sph.py) · Reviewed 2026-12-12 · particles.batch with engine sph adapts Warp’s neighbour-query kernels. The worker keeps seeded copies in separate boxes with a smoothing-length gap and uses spacing to set the smoothing length.
  **Limit** · The example uses its own unit system. Equal numeric dt or velocity across the two engines does not give an equivalent physical test.
