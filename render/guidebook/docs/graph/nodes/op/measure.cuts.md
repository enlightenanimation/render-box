# measure.cuts

Render Box operation · `op:measure.cuts`

Checks a video's hard cuts against its planned cut list: cuts lists the planned cut times in seconds (none for one continuous shot).

- Source: ops.py (OPS['measure.cuts'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: edit timing, measure.cuts, shot boundaries, 镜头切点检测

## Guidance

Checks a video's hard cuts against its planned cut list: cuts lists the planned cut times in seconds (none for one continuous shot). The picture is decoded to small grey frames; a frame whose mean absolute difference from the one before reaches threshold (default 0.25, 0 to 1) and peaks there is a cut. A change that comes back to the earlier picture within two frames is a flash and counts as a spurious cut. Blockers: the picture changes at all; every planned cut found within tolerance_frames (default 2); no spurious cut. A warning: the mean offset over half the tolerance. Dissolves are not detected, so a plan lists hard cuts only. Writes out/metrics.json with each missed and spurious cut's time and frame and a score from 0 to 1. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.cuts: writes out/metrics.json

## Linked from

- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [PySceneDetect detector documentation](https://www.scenedetect.com/docs/latest/api/detectors.html) · Reviewed 2026-12-12 · measure.cuts compares successive grayscale frames with a fixed threshold and checks peaks against planned hard cuts. An independent PySceneDetect run can provide an adaptive baseline.
  **Limit** · PySceneDetect is a separate comparator. Record its color features, window and scene-length rule, use a common matching tolerance and tune on other clips. Count false detections during flashes and pans.
- [TransNet V2 paper](https://arxiv.org/abs/2008.04838) · Reviewed 2026-12-12 · For measure.cuts, this paper gives a learned shot transition method for a possible external comparison.
  **Limit** · A shot transition can span several frames. Freeze a hard-cut labeling rule and check model rights and resource limits before any trial.
