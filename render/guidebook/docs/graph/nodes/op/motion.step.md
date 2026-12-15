# motion.step

Render Box operation · `op:motion.step`

Holds animation curves on twos, threes or more, and steps mouth shapes, in plain Python: the limited animation of anime and cel work for curves made smooth.

- Source: ops.py (OPS['motion.step'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: motion.step, 动画一拍二抽帧

## Guidance

Holds animation curves on twos, threes or more, and steps mouth shapes, in plain Python: the limited animation of anime and cel work for curves made smooth. file is a face.json (render.face_curves.v1, from face.from_audio, face.visemes or video.pose_track) or a .curves.jsonl (from motion.retarget or human.build). hold (default 2) is how many frames each pose stays: frame i shows frame i - i % hold. For a face, levels (2 to 21) rounds each shape weight to that many even steps from 0 to 1, so a mouth snaps between a few drawn shapes instead of sliding (4 or 5 reads as cel mouths); names limits levels to the listed shapes (jawOpen, mouthClose ...). Bone curves are only held. Hold the body and the face alike, keep the camera smooth, and turn motion blur off for stepped shots. Writes out/<the file's name> and out/step.json (how many values changed). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for holding curves on twos and threes. Not for smoothing motion: use motion.spring.

## Choice

- Best for: holding curves on twos and threes
- Not for: smoothing motion
- Instead: `motion.spring`
- Costs: cpu on cpu, start 45.0 s, 0.1 s per call (estimate)
- Limits: For a face, levels (2 to 21) rounds each shape weight to that many even steps from 0 to 1, so a mouth snaps between a few drawn shapes inste; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['motion.step'] guidance
- Evidence (costs, estimate): design estimate, not a live call: plain Python over the curve rows
- Evidence (limits, row): ops.py OPS['motion.step'] params and guidance
- Evidence (instead, row): ops.py OPS['motion.spring'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Limited animation: drawings held on twos, as Williams' The Animator's Survival Kit teaches](https://en.wikipedia.org/wiki/Limited_animation) · Reviewed 2026-12-14 · motion.step applies the animator's practice of holding each drawing for two or more frames to recorded curves; the code is Render Box's own plain Python.
  **Limit** · Holding a smooth curve gives on-twos timing but not the drawn spacing a key animator would choose; mouth levels are even steps, not chosen shapes.
