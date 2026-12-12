# physics.measure

Render Box operation · `op:physics.measure`

Measures a physics.batch or physics.run result again (its out/rows.npz as trace, with the same model) without stepping it: other measures, or another body.

- Source: ops.py (OPS['physics.measure'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: physics checks, physics.measure, simulation stability, 物理验证

## Guidance

Measures a physics.batch or physics.run result again (its out/rows.npz as trace, with the same model) without stepping it: other measures, or another body. Each sampled state is replayed in MuJoCo C. measures: upright (start, final and lowest centre-of-mass height, final tilt, fallen, upright), displacement (end minus start, horizontal distance, path length), energy (potential plus kinetic, drift and largest deviation as a share of the start), penetration (deepest contact and its time), contacts (one event a contact pair begins: time, the two bodies and geoms, normal force, impulse over one step, point; at most 64 a row; for sound, sample with stride 1), strain (a flex model's cloth or rope: each edge's length over its rest length, largest and 95th percentile), limits and speed (physics.run's). report.json's stability judges every row against the measures asked, and frames, frame_row, cameras, frame_size and frame_renderer render verification frames into out/frames/, all as physics.run does, as does export_row with its caches. Writes out/measures.json and out/report.json. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.measure: writes out/measures.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.measure: its guidance names mujoco

## Linked from

- [render-box-robotics-export](../skill/render-box-robotics-export.md) (`skill:render-box-robotics-export`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo forward computation without integration](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html) · Reviewed 2026-12-12 · physics.measure takes the same model and a saved rows.npz as trace. Select measures and set penetration_tolerance or limit_tolerance for a new analysis of recorded states.
  **Limit** · Kinematics or forward computation recovers quantities at stored samples. Contact events between samples cannot be reconstructed by changing thresholds.
