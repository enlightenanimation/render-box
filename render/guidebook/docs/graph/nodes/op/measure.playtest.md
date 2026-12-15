# measure.playtest

Render Box operation · `op:measure.playtest`

A difficulty report from 3 to 200 plays of one game.

- Source: ops.py (OPS['measure.playtest'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.playtest, 游戏难度报告

## Guidance

A difficulty report from 3 to 200 plays of one game. Each of plays is one interactive.play summary (its out/play.json) of the same game under another seed or input script, and each script names a goal. out/playtest.json gives clear_rate (the share of plays that reached the goal), difficulty (trivial from 0.95, easy from 0.8, fair from 0.4, hard from 0.1, else unfair), the least, median and most ticks to the goal, how many plays stalled, and the share of plays that reached each milestone, which shows where players stop. clear_min and clear_max state the band the design asks for, and clear_rate fails outside it; repeatable fails when a play's two passes disagreed. It reads results: it does not play. Write the input scripts yourself, one per way of playing, and vary the seed. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for difficulty from many plays. Not for playing once: use interactive.play.

## Choice

- Best for: difficulty from many plays
- Not for: playing once
- Instead: `interactive.play`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['measure.playtest'] guidance
- Evidence (costs, estimate): design estimate, not a live call: up to 200 small JSON files read
- Evidence (limits, row): ops.py OPS['measure.playtest'] params and guidance
- Evidence (instead, row): ops.py OPS['interactive.play'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.playtest: writes out/playtest.json

## Linked from

- [render-box-playable-game-prototype](../skill/render-box-playable-game-prototype.md) (`skill:render-box-playable-game-prototype`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Python statistics: median](https://docs.python.org/3/library/statistics.html#statistics.median) · Reviewed 2026-12-13 · measure.playtest reports the least, median and most ticks to the goal and the share of plays that reached it, from the play summaries it is given.
  **Limit** · The plays are scripted or seeded inputs, not people. A clear rate says how those scripts fared, not how a player will feel, and three plays are a thin sample.
