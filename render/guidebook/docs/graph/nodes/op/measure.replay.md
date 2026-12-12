# measure.replay

Render Box operation · `op:measure.replay`

Checks that a call replays: record and rerun are two records of the same call, the first and a second run of it with nothing cached (each a run.json, render.run.v1, or a call record, render.result.v2, saved as a file).

- Source: ops.py (OPS['measure.replay'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.replay, replay comparison, verify replay, 回放对比

## Guidance

Checks that a call replays: record and rerun are two records of the same call, the first and a second run of it with nothing cached (each a run.json, render.run.v1, or a call record, render.result.v2, saved as a file). Blockers: the same op, version and inputs (and params, when both are run.json); two distinct calls that each ran (a cached answer is the same call, never a rerun); at least one output; and the outputs equal by sha256 (mode exact, the default) or, with mode tolerance, each output that differs passed as a pair, first[i] from the record and second[i] from the rerun, within tolerance: pictures and video by mean absolute difference per frame (0 to 1), naming the first divergent frame; sound by the difference's level, under -tolerance_db dBFS (default 120); JSON by its largest numeric difference; anything else byte for byte. Writes out/metrics.json: the checks, replay.match and replay.first_divergence, and score 1 or 0 (a replay is a blocker, never a reward). Engines that are exact by hash: 2D raster, FFmpeg with a pinned build, Cycles on CPU with a fixed seed; browsers, GLSL and GPU solvers by tolerance. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.replay: writes out/metrics.json
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row measure.replay: its guidance names ffmpeg

## Linked from

- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [Blender build determinism digest with golden files per bpy version](../verifier/bpy-determinism-digest-harness.md) (`verifier:bpy-determinism-digest-harness`) alternative to this
- [Exact deterministic physics checkpoint reference](../verifier/exact-deterministic-physics-checkpoint-reference.md) (`verifier:exact-deterministic-physics-checkpoint-reference`) alternative to this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Python hashlib SHA-256 digest API](https://docs.python.org/3/library/hashlib.html) · Reviewed 2026-12-12 · measure.replay compares recorded SHA-256 outputs in exact mode after checking operation, version, inputs and distinct executed calls. Parameter digests are compared when present in both records.
  **Limit** · A cache hit cannot serve as a second run. Tolerance mode requires paired files for different digests. Matching bytes alone establish no creative correctness.
