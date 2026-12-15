# interactive.bots

Render Box operation · `op:interactive.bots`

Writes input scripts for many plays of one game, by rule and by seed.

- Source: ops.py (OPS['interactive.bots'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: interactive.bots, 游戏机器人试玩脚本

## Guidance

Writes input scripts for many plays of one game, by rule and by seed. script is your own studio.input_script.v1 with its ticks, goal and milestones; each bot's copy has its inputs replaced. move lists 1 to 8 of the game's movement actions, the forward one first, and act lists up to 8 others (jump, fire). genre sets the rhythm: platformer holds forward and presses an act action every third of a second to a second and a half, with a step back now and then when move names a second action; survival changes direction every quarter second to a second; puzzle taps one action at a time. Writes count scripts (default 8, up to 64) as out/bots/0001.json and on, and out/bots.json, which lists them with their seeds. The same seed gives the same scripts. A bot does not see the game, so a goal none of them reaches may still be reachable: keep your hand-written winning script as the proof. Play each with interactive.play, then read the summaries together with measure.playtest. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for many seeded input scripts for one game. Not for playing one script: use interactive.play.

## Choice

- Best for: many seeded input scripts for one game
- Not for: playing one script
- Instead: `interactive.play`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: move lists 1 to 8 of the game's movement actions, the forward one first, and act lists up to 8 others (jump, fire); Writes count scripts (default 8, up to 64) as out/bots/0001; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['interactive.bots'] guidance
- Evidence (costs, estimate): design estimate, not a live call: small JSON files written
- Evidence (limits, row): ops.py OPS['interactive.bots'] params and guidance
- Evidence (instead, row): ops.py OPS['interactive.play'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-playable-game-prototype](../skill/render-box-playable-game-prototype.md) (`skill:render-box-playable-game-prototype`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Python random: reproducibility](https://docs.python.org/3/library/random.html#notes-on-reproducibility) · Reviewed 2026-12-13 · interactive.bots draws each bot's presses from Python's seeded random.Random, so one seed gives the same input scripts again.
  **Limit** · The bots press by rule and by chance; they do not see the game. A goal no bot reaches shows a hard or broken level, not which of the two.
