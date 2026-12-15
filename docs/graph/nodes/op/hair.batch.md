# hair.batch

Render Box operation · `op:hair.batch`

Steps many copies (rows) of a head of hair at once on a GPU with Warp (Apache-2.0), as strands under XPBD: stretch, bending (bend_compliance, default 1e-6; higher is softer), roots pinned to the head, the head and the floor pushed out.

- Source: ops.py (OPS['hair.batch'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: hair simulation, hair.batch, strand dynamics, 毛发模拟

## Guidance

Steps many copies (rows) of a head of hair at once on a GPU with Warp (Apache-2.0), as strands under XPBD: stretch, bending (bend_compliance, default 1e-6; higher is softer), roots pinned to the head, the head and the floor pushed out. The head is a sphere of radius (0.1 m) at center (0 0 1.6, z up), the roots spread over its top cap_deg (75) degrees; strands (2,000, at most 20,000), segments (12, at most 32) and length (0.25 m) shape it. gravity, wind (three numbers), gust (wind's sway, 0 to 1 of it), damping (0.02) and head_sway (amplitude m and frequency Hz along x) move it; dt (1/240 s), iterations (6) and steps (up to 20,000) run it; stride samples (default steps/20). Rows differ by seed (roots and gust phase); count up to 256, at most 4,000,000 particles a call. Measures a row: stretch_max (a segment's largest stretch over its rest length; under 0.1 is good, raise iterations if not), head_penetration_max_m, root_drift_max_m, tip_sway_m, below_floor_share, diverged. export_row writes that row's out/cache/hair.obj (the strands as polylines) and out/cache/hair.pc2 (every sample, Blender's Mesh Cache PC2), which previs and matte load as a curve object. Writes out/rows.npz (positions [row, sample, particle, xyz]), out/measures.json, out/report.json and, after a compile, out/kernel_cache.tar to name as kernel_cache next time. Rows that do not fit in GPU memory fail the call PHYSICS_OVERFLOW. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for many hair strand simulations at once on a GPU. Not for capes and straps: use motion.spring.

## Choice

- Best for: many hair strand simulations at once on a GPU
- Not for: capes and straps
- Instead: `motion.spring`
- Costs: cpu on g4, l4, start 45.0 s, 5.0 s per call (estimate), 2.0 GiB VRAM
- Limits: strands (2,000, at most 20,000), segments (12, at most 32) and length (0; dt (1/240 s), iterations (6) and steps (up to 20,000) run it; count up to 256, at most 4,000,000 particles a call; wall 900 s
- Evidence (best_for, row): ops.py OPS['hair.batch'] guidance
- Evidence (costs, estimate): design estimate: one Warp thread a strand, 2,000 strands of 13 particles x 6 iterations a step is well under a millisecond a step on a G4 or L4; the CPU fallbac
- Evidence (limits, row): ops.py OPS['hair.batch'] params and guidance
- Evidence (instead, row): ops.py OPS['motion.spring'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row hair.batch: writes out/measures.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row hair.batch: its guidance names Blender

## Linked from

- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-system-identification-and-parameter-fitting](../skill/render-box-system-identification-and-parameter-fitting.md) (`skill:render-box-system-identification-and-parameter-fitting`) uses this
- [render-box-validation-against-experiment-or-theory](../skill/render-box-validation-against-experiment-or-theory.md) (`skill:render-box-validation-against-experiment-or-theory`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Fur and fibre objects](../style/abstract-3d-motion-design--fur-and-fibre-objects.md) (`style:abstract-3d-motion-design/fur-and-fibre-objects`) uses this
- [Cloth, rope and thin shells](../system/cloth-rope-and-thin-shells.md) (`system:cloth-rope-and-thin-shells`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [XPBD paper by Macklin, Müller and Chentanez](https://matthias-research.github.io/pages/publications/XPBD.pdf) · Reviewed 2026-12-12 · For hair.batch, record dt, steps, iterations, bend_compliance and the segment rest length calculated from length and segments. Compare stretch over equal simulated durations.
  **Limit** · XPBD describes a general solver. bend_compliance controls bending. Check strand stretch, moving roots and collisions independently, and distinguish output stride from solver steps.
- [Müller, Chentanez and Kim on inextensible hair and fur](https://matthias-research.github.io/pages/publications/FTLHairFur.pdf) · Reviewed 2026-12-12 · hair.batch exposes bend_compliance, iterations, dt, strands and segments. The paper motivates a controlled comparison of stretch_max and root_drift_max_m for the same head motion and forcing.
  **Limit** · The paper introduces a different strand solver. The worker applies sequential XPBD constraints with head and floor projection. Do not assume exact inextensibility or full strand interaction.
