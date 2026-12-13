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

Steps many copies (rows) of a head of hair at once on a GPU with Warp (Apache-2.0), as strands under XPBD: stretch, bending (bend_compliance, default 1e-6; higher is softer), roots pinned to the head, the head and the floor pushed out. The head is a sphere of radius (0.1 m) at center (0 0 1.6, z up), the roots spread over its top cap_deg (75) degrees; strands (2,000, at most 20,000), segments (12, at most 32) and length (0.25 m) shape it. gravity, wind (three numbers), gust (wind's sway, 0 to 1 of it), damping (0.02) and head_sway (amplitude m and frequency Hz along x) move it; dt (1/240 s), iterations (6) and steps (up to 20,000) run it; stride samples (default steps/20). Rows differ by seed (roots and gust phase); count up to 256, at most 4,000,000 particles a call. Measures a row: stretch_max (a segment's largest stretch over its rest length; under 0.1 is good, raise iterations if not), head_penetration_max_m, root_drift_max_m, tip_sway_m, below_floor_share, diverged. export_row writes that row's out/cache/hair.obj (the strands as polylines) and out/cache/hair.pc2 (every sample, Blender's Mesh Cache PC2), which previs and matte load as a curve object. Writes out/rows.npz (positions [row, sample, particle, xyz]), out/measures.json, out/report.json and, after a compile, out/kernel_cache.tar to name as kernel_cache next time. Rows that do not fit in GPU memory fail the call PHYSICS_OVERFLOW. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row hair.batch: writes out/measures.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row hair.batch: its guidance names Blender

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [XPBD paper by Macklin, Müller and Chentanez](https://matthias-research.github.io/pages/publications/XPBD.pdf) · Reviewed 2026-12-12 · For hair.batch, record dt, steps, iterations, bend_compliance and the segment rest length calculated from length and segments. Compare stretch over equal simulated durations.
  **Limit** · XPBD describes a general solver. bend_compliance controls bending. Check strand stretch, moving roots and collisions independently, and distinguish output stride from solver steps.
- [Müller, Chentanez and Kim on inextensible hair and fur](https://matthias-research.github.io/pages/publications/FTLHairFur.pdf) · Reviewed 2026-12-12 · hair.batch exposes bend_compliance, iterations, dt, strands and segments. The paper motivates a controlled comparison of stretch_max and root_drift_max_m for the same head motion and forcing.
  **Limit** · The paper introduces a different strand solver. The worker applies sequential XPBD constraints with head and floor projection. Do not assume exact inextensibility or full strand interaction.
