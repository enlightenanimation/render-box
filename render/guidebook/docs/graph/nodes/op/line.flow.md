# line.flow

Render Box operation · `op:line.flow`

Runs a serial production or warehouse line over a shift by discrete events: stations with cycle times, parallel servers and breakdowns, finite buffers, belts that take time, items that block and starve (Python heapq, on CPU).

- Source: ops.py (OPS['line.flow'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: line.flow, 管网流量计算

## Guidance

Runs a serial production or warehouse line over a shift by discrete events: stations with cycle times, parallel servers and breakdowns, finite buffers, belts that take time, items that block and starve (Python heapq, on CPU). line is a render.line.v1 .json: {"shift_s", "warmup_s", "arrival": {"interval_s"} or {"saturated": true}, "stations": [{"id", "cycle_s", "servers", "buffer", "transport_s", "mtbf_s", "mttr_s"}]} in flow order, at most 64; a time is seconds or [mean, sd] (a gamma draw). Rows (count up to 64) differ by seed. Measures a row: throughput_per_h, made, lead_time_mean_s, lead_time_p95_s, wip_mean, bottleneck, and per station busy, down, blocked and starved shares and queue_mean. export_row writes out/events.json (each item's start and end at each station) for a Gantt chart, a page or a film. Physics of the cell (arms, cartons on the belt) stays in physics.run; this op answers throughput over a shift. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for discrete-event production and warehouse lines. Not for crowds of people: use crowd.run.

## Choice

- Best for: discrete-event production and warehouse lines
- Not for: crowds of people
- Instead: `crowd.run`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: [{"id", "cycle_s", "servers", "buffer", "transport_s", "mtbf_s", "mttr_s"}]} in flow order, at most 64; Rows (count up to 64) differ by seed; wall 900 s
- Evidence (best_for, row): ops.py OPS['line.flow'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a three-station line over a ten-hour shift in well under a second; a run costs about the items made times the stations
- Evidence (limits, row): ops.py OPS['line.flow'] params and guidance
- Evidence (instead, row): ops.py OPS['crowd.run'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row line.flow: writes out/measures.json

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Little, A Proof for the Queuing Formula: L = lambda W (Operations Research 1961)](https://doi.org/10.1287/opre.9.3.383) · Reviewed 2026-12-14 · line.flow reports wip_mean from throughput and lead time by Little's law; a single exponential station must match the M/M/1 waiting time before a line is trusted.
  **Limit** · Little's law holds for long-run averages of a stable system; a short shift or an overloaded line breaks it, so set warmup_s and check that the queue does not grow.
- [Kendall, Stochastic processes occurring in the theory of queues and their analysis by the method of the imbedded Markov chain (1953)](https://doi.org/10.1214/aoms/1177728975) · Reviewed 2026-12-14 · line.flow's stations are G/G/c servers in Kendall's notation with finite buffers; state each station's cycle distribution and servers in the report.
  **Limit** · A serial line with operation-dependent breakdowns is a model; assembly merges, routing choices and operators shared between stations are not represented.
