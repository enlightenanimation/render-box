# crowd.run

Render Box operation · `op:crowd.run`

Walks many simple agents to their goals around each other and around obstacles (a social-force rule with a position correction, NumPy, no learned policy): the people in a street, a hall or a stadium.

- Source: ops.py (OPS['crowd.run'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: crowd simulation, crowd.run, pedestrian movement, 人群模拟

## Guidance

Walks many simple agents to their goals around each other and around obstacles (a social-force rule with a position correction, NumPy, no learned policy): the people in a street, a hall or a stadium. crowd is a render.crowd.v1 .json: {"schema": "render.crowd.v1", "area": [x0, y0, x1, y1], "obstacles": [{"center": [x, y], "radius": r}], "groups": [{"id", "count", "spawn": [x0, y0, x1, y1], "goal": [x0, y0, x1, y1], "speed": [mean, sd] m/s, "radius" m, "variants": [the looks the group wears]}]}, metres, z up, at most 20,000 agents. dt (0.1 s) and steps (up to 20,000) run it, stride samples (default steps/100). Rows differ by seed (spawn and goal points, speeds and looks); count up to 64, at most 50,000,000 agent steps a call. Variants are dealt so neighbours within variant_reach metres at the start wear different ones when the group has enough. Measures a row: collisions (pairs overlapping by more than 10 % of their radii, counted each sample), clearance_min_m, obstacle_penetration_max_m, reached_share, stuck_share, speed_mean, variant_repeats. export_row writes that row's out/cache/tracks.json (render.tracks.v1: each agent's position and yaw a sample, group, variant and radius) for previs and matte to place a figure along each track. Writes out/rows.npz, out/measures.json and out/report.json. Repeats to the bit. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row crowd.run: writes out/measures.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row crowd.run: its guidance names numpy

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Social Force Model for Pedestrian Dynamics](https://arxiv.org/abs/cond-mat/9805244) · Reviewed 2026-12-12 · For crowd.run, hold pedestrian objectives, preferred speeds and obstacle geometry fixed when varying interaction parameters.
  **Limit** · Arrival totals can mask collisions and deadlocks. A synthetic corridor cannot establish real-world crowd behavior.
- [Seyfried et al. on measured pedestrian flow through bottlenecks](https://arxiv.org/abs/physics/0702004) · Reviewed 2026-12-12 · crowd.run can export one row of agent tracks. Configure crowd groups and circular obstacles, record seed and stride, and derive passage flow at a fixed cross-section for an independent comparison.
  **Limit** · The local model combines social-force steering with position correction. Check geometry, incoming density and individual speeds before comparing to the experiment. No calibrated flow or safety prediction is supplied.
