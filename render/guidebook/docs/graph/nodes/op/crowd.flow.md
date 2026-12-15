# crowd.flow

Render Box operation · `op:crowd.flow`

Walls and doors for crowd.run, and the density and flow a crowd produced, NumPy on CPU.

- Source: ops.py (OPS['crowd.flow'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: crowd.flow, 人群疏散流动模拟

## Guidance

Walls and doors for crowd.run, and the density and flow a crowd produced, NumPy on CPU. flow is a render.crowd_flow.v1 .json with a method: walls (walls and doors as segments [x0, y0, x1, y1]: overlapping circle posts along each wall, the doors left clear, as out/obstacles.json to paste into crowd.json's obstacles) or measure (rows, crowd.run's out/rows.npz, and the area, cell, walls, doors and zones: peak density per square metre and the time share above each Fruin level of service, crossings of each door line and the specific flow in persons per metre per second, speed and density pairs a zone for a fundamental diagram, and wall_clearance_min_m: a centre closer than half a radius to a wall went through it). Writes out/flow.json and out/metrics.json with pass (peak density under density_max, no agent through a wall). State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for walls, doors and density maps for crowds. Not for walking the agents: use crowd.run.

## Choice

- Best for: walls, doors and density maps for crowds
- Not for: walking the agents
- Instead: `crowd.run`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['crowd.flow'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a 6 m wall with a door in 1 ms; 60 agents over 601 samples measured in 3 ms
- Evidence (limits, row): ops.py OPS['crowd.flow'] params and guidance
- Evidence (instead, row): ops.py OPS['crowd.run'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row crowd.flow: writes out/obstacles.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row crowd.flow: its guidance names numpy

## Linked from

- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this
- [Crowds, traffic and agents](../system/crowds-traffic-and-agents.md) (`system:crowds-traffic-and-agents`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Fundamental diagram of pedestrian movement revisited](https://doi.org/10.1088/1742-5468/2005/10/P10002) · Reviewed 2026-12-14 · crowd.flow's measure method reports speed and density pairs in zones and the specific flow through a door, the quantities this paper measures and compares.
  **Limit** · Density is counted in square cells, not Voronoi cells, so a cell smaller than about 1 m reads noisy; flow counts crossings of a straight door line only.
