# video.flow_raft

Render Box operation · `op:video.flow_raft`

Learned dense optical flow with SEA-RAFT (Princeton VL, BSD-3-Clause), its medium model trained on Spring (79 MB, BSD-3-Clause), on CPU: every pixel's motion between each frame and the next, sharp at object edges and through large or...

- Source: ops.py (OPS['video.flow_raft'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: SEA-RAFT optical flow, learned optical flow, video.flow_raft, 光流估计

## Guidance

Learned dense optical flow with SEA-RAFT (Princeton VL, BSD-3-Clause), its medium model trained on Spring (79 MB, BSD-3-Clause), on CPU: every pixel's motion between each frame and the next, sharp at object edges and through large or fast motion, thin parts and low texture. frames names 2 to 120 pictures of one size, in order (cut them with video.frames). width (px, default 960, the size it was trained at; never above the source) is the size it reads; iters (default 4) is its refinement steps, more for harder motion at more time. Each pair is read forward and backward and a pixel agrees when the backward flow brings it home (occluded, out-of-frame and unsure pixels do not). Writes out/flow.json (each pair's median, 95th percentile and mean motion over the agreeing pixels, the share that agree, seconds a pair) and out/flow.npz (flow: frame pairs x field height x field width x [dx, dy, agrees], float16, in source px), the same form as video.point_track dense. Best for retiming and motion blur from footage, a paint or glitch pass held to moving footage (datamosh-style pixel pushing), cut and motion analysis where the quick flow blurs edges. Not for a few named points: use video.point_track; not for a flat surface: use video.planar_track; not for people's joints: use video.pose_track; not for a quick look at a long clip: use video.point_track dense, which is far cheaper. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for sharp dense motion of every pixel between frames. Not for tracking a few named points: use video.point_track.

## Choice

- Best for: sharp dense motion of every pixel between frames
- Not for: tracking a few named points
- Instead: `video.point_track`
- Costs: cpu on cpu, start 45.0 s, 4 s per image (estimate)
- Limits: wall 3600 s
- Evidence (best_for, row): ops.py OPS['video.flow_raft'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['video.flow_raft'] params and guidance
- Evidence (instead, row): ops.py OPS['video.point_track'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row video.flow_raft: writes out/flow.json
- uses [sea-raft-code](../tool/sea-raft-code.md) (`tool:sea-raft-code`): ops.py row video.flow_raft: its guidance names SEA-RAFT
- uses [sea-raft-m-spring](../tool/sea-raft-m-spring.md) (`tool:sea-raft-m-spring`): ops.py row video.flow_raft: its guidance names SEA-RAFT

## Linked from

- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`) uses this
- [sea-raft-code](../tool/sea-raft-code.md) (`tool:sea-raft-code`) uses this
- [sea-raft-m-spring](../tool/sea-raft-m-spring.md) (`tool:sea-raft-m-spring`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SEA-RAFT README](https://github.com/princeton-vl/SEA-RAFT) · Reviewed 2026-12-14 · video.flow_raft: simpler, faster, more accurate RAFT; 2.3x faster; points to newer WAFT; BSD-3-Clause
  **Limit** · The medium and large checkpoints share weights and differ in iterations, so more iterations is the only step up.
- [SEA-RAFT L checkpoints](https://github.com/princeton-vl/SEA-RAFT/issues/9) · Reviewed 2026-12-14 · video.flow_raft: the authors say L and M share weights
  **Limit** · The medium and large checkpoints share weights and differ in iterations, so more iterations is the only step up.
- [Which model is better to use](https://github.com/princeton-vl/SEA-RAFT/issues/4) · Reviewed 2026-12-14 · video.flow_raft: the authors advise quick tests with the provided weights
  **Limit** · The medium and large checkpoints share weights and differ in iterations, so more iterations is the only step up.
