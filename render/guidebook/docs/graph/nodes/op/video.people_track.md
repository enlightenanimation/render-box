# video.people_track

Render Box operation · `op:video.people_track`

Follows several filmed people at once, each with body, feet, face and both hands (133 points a person), where video.pose_track reads one person and no fingers: rtmlib (Apache-2.0) runs YOLOX-m and RTMW whole-body (both Apache-2.0, 0.31...

- Source: ops.py (OPS['video.people_track'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.people_track, 多人姿态跟踪

## Guidance

Follows several filmed people at once, each with body, feet, face and both hands (133 points a person), where video.pose_track reads one person and no fingers: rtmlib (Apache-2.0) runs YOLOX-m and RTMW whole-body (both Apache-2.0, 0.31 GB together) on CPU. people is the most followed in a frame (default 2, at most 8; the largest are kept), fps the frames read a second (default 12), max_seconds the length read (default 20); at most 3600 frames a call. Writes out/people.json: for every frame each person's id, box and 133 points as [x, y, score] in the pixels of size (the clip scaled to at most 960 on its long side), with groups naming which points are the body, feet, face and each hand; and out/report.json: each id's frames and mean hand score. An id is kept while a person stays in view, also when two people cross, and starts again after 15 frames out of sight; it is never proof of who a person is. A point under 0.3 is not to be trusted. It writes points, not a skeleton clip: for a BVH of one person use video.pose_track or video.mocap. Use it only on footage you have the right to use, with the documented consent of the people shown. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for several people, 133 points each. Not for one person on CPU: use video.pose_track.

## Choice

- Best for: several people, 133 points each
- Not for: one person on CPU
- Instead: `video.pose_track`
- Costs: cpu on cpu, start 45.0 s, 4 s per input_second (estimate)
- Limits: people is the most followed in a frame (default 2, at most 8; at most 3600 frames a call; for every frame each person's id, box and 133 points as [x, y, score] in the pixels of size (the clip scaled to at most 960 on its long side; wall 1800 s
- Model: YOLOX-m and RTMW whole-body
- Evidence (best_for, row): ops.py OPS['video.people_track'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a detector and a whole-body pass a frame on CPU at 12 frames a second; the models were never run here, untimed until an image 
- Evidence (limits, row): ops.py OPS['video.people_track'] params and guidance
- Evidence (instead, row): ops.py OPS['video.pose_track'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row video.people_track: writes out/people.json
- uses [rtmlib](../tool/rtmlib.md) (`tool:rtmlib`): ops.py row video.people_track: its guidance names rtmlib

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [rtmlib](../tool/rtmlib.md) (`tool:rtmlib`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [rtmlib](https://github.com/Tau-J/rtmlib) · Reviewed 2026-12-13 · video.people_track runs YOLOX-m and RTMW whole-body through rtmlib on CPU and follows up to 8 people with 133 points each.
  **Limit** · Points are 2D image positions with a score, not 3D motion; people who cross or leave the frame can change id. Untimed until an image is built with it.
