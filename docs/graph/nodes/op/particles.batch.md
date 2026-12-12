# particles.batch

Render Box operation · `op:particles.batch`

Steps many copies (rows) of a block of fluid particles at once on a GPU and samples their positions: splashes, pours and dam breaks to choose from or to drive a render.

- Source: ops.py (OPS['particles.batch'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: fluid simulation, particle dynamics, particles.batch, 流体模拟

## Guidance

Steps many copies (rows) of a block of fluid particles at once on a GPU and samples their positions: splashes, pours and dam breaks to choose from or to drive a render. engine mpm (default): Newton's implicit MPM (Apache-2.0), water, metres and seconds, z up, a ground plane, every row a separate world, dt default 1/120 s, spacing default 0.025 m, voxel_size default twice the spacing, viscosity default 0. engine sph: Warp's SPH example kernels (Apache-2.0) in the example's own units, y up, in a box, spacing default 0.8. block is the particles a side (three counts, default 25 20 20 = 10,000), height lifts the block, velocity (three numbers) starts it moving, jitter (0 to 1 of the spacing, default 0.25) and seed shake each row's start so rows differ. count rows (up to 256), steps (up to 20,000) and stride (default steps/20). At most 4,000,000 particles a call. Writes out/rows.npz (row_id, t, positions as [row, sample, particle, xyz] float32, final_velocities, diverged), out/measures.json (centre of mass, highest particle, spread, share below the floor a row) and out/report.json (state_hash, output_hash, cache). A call that compiled kernels writes out/kernel_cache.tar: name it as kernel_cache next time. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row particles.batch: writes out/measures.json
- uses [Newton](../tool/newton-physics.md) (`tool:newton-physics`): ops.py row particles.batch: its guidance runs Newton: "…engine mpm (default): Newton's implicit MPM (Apache-2.0), water, metres and seconds, z up, a ground plane, e…"

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
