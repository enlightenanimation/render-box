# crowd.run

Render Box operation · `op:crowd.run`

Walks many simple agents to their goals around each other and around obstacles (a social-force rule with a position correction, NumPy, no learned policy): the people in a street, a hall or a stadium.

- Source: ops.py (OPS['crowd.run'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: crowd simulation, crowd.run, pedestrian movement, 人群模拟
- 'crowd simulation' also names, in rank order: `skill:render-box-simulation-study`, `system:crowds-traffic-and-agents`

## Guidance

Walks many simple agents to their goals around each other and around obstacles (a social-force rule with a position correction, NumPy, no learned policy): the people in a street, a hall or a stadium. crowd is a render.crowd.v1 .json: {"schema": "render.crowd.v1", "area": [x0, y0, x1, y1], "obstacles": [{"center": [x, y], "radius": r}], "groups": [{"id", "count", "spawn": [x0, y0, x1, y1], "goal": [x0, y0, x1, y1], "speed": [mean, sd] m/s, "radius" m, "variants": [the looks the group wears]}]}, metres, z up, at most 20,000 agents. A group may add "waypoints" (up to 32 boxes visited in order before its goal) and the crowd "gates" ([{"center", "radius", "closed": [[t0, t1], ...] s}]: circles that block only while closed, a door or a crossing signal). dt (0.1 s) and steps (up to 20,000) run it, stride samples (default steps/100). Rows differ by seed (spawn and goal points, speeds and looks); count up to 64, at most 50,000,000 agent steps a call. Variants are dealt so neighbours within variant_reach metres at the start wear different ones when the group has enough. Measures a row: collisions (pairs overlapping by more than 10 % of their radii, counted each sample), clearance_min_m, obstacle_penetration_max_m, reached_share, stuck_share, speed_mean, variant_repeats. out/start.json holds row 0's drawn agents, the crowd, dt and reach, so a page walks the same crowd with the same step (the interactive simulation demo skill's crowd_step.mjs, equal within float rounding). export_row writes that row's out/cache/tracks.json (render.tracks.v1: each agent's position and yaw a sample, group, variant and radius) for previs and matte to place a figure along each track. Writes out/rows.npz, out/measures.json and out/report.json. Repeats to the bit. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for many agents walking to goals around obstacles. Not for tracked real people: use track.ground.

## Choice

- Best for: many agents walking to goals around obstacles
- Not for: tracked real people
- Instead: `track.ground`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: [the looks the group wears]}]}, metres, z up, at most 20,000 agents; A group may add "waypoints" (up to 32 boxes visited in order before its goal) and the crowd "gates" ([{"center", "radius", "closed"; 1 s) and steps (up to 20,000) run it, stride samples (default steps/100); wall 1800 s
- Evidence (best_for, row): ops.py OPS['crowd.run'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 8 Dec 2026: 600 agents x 300 steps in about 2 s in NumPy; a step costs about the agent count (a uniform grid finds the neighbours)
- Evidence (limits, row): ops.py OPS['crowd.run'] params and guidance
- Evidence (instead, row): ops.py OPS['track.ground'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row crowd.run: writes out/measures.json
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row crowd.run: its guidance names boxes
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row crowd.run: its guidance names numpy

## Linked from

- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`) uses this
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-game-or-toy-physics-prototype](../skill/render-box-game-or-toy-physics-prototype.md) (`skill:render-box-game-or-toy-physics-prototype`) uses this
- [render-box-interactive-simulation-demo](../skill/render-box-interactive-simulation-demo.md) (`skill:render-box-interactive-simulation-demo`) uses this
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this
- [render-box-system-identification-and-parameter-fitting](../skill/render-box-system-identification-and-parameter-fitting.md) (`skill:render-box-system-identification-and-parameter-fitting`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this
- [render-box-validation-against-experiment-or-theory](../skill/render-box-validation-against-experiment-or-theory.md) (`skill:render-box-validation-against-experiment-or-theory`) uses this
- [Crowds, traffic and agents](../system/crowds-traffic-and-agents.md) (`system:crowds-traffic-and-agents`) uses this
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Social Force Model for Pedestrian Dynamics](https://arxiv.org/abs/cond-mat/9805244) · Reviewed 2026-12-12 · For crowd.run, hold pedestrian objectives, preferred speeds and obstacle geometry fixed when varying interaction parameters.
  **Limit** · Arrival totals can mask collisions and deadlocks. A synthetic corridor cannot establish real-world crowd behavior.
- [Seyfried et al. on measured pedestrian flow through bottlenecks](https://arxiv.org/abs/physics/0702004) · Reviewed 2026-12-12 · crowd.run can export one row of agent tracks. Configure crowd groups and circular obstacles, record seed and stride, and derive passage flow at a fixed cross-section for an independent comparison.
  **Limit** · The local model combines social-force steering with position correction. Check geometry, incoming density and individual speeds before comparing to the experiment. No calibrated flow or safety prediction is supplied.
