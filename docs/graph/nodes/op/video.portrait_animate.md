# video.portrait_animate

Render Box operation · `op:video.portrait_animate`

Makes one still face perform a filmed performance, with LivePortrait (MIT, its human weights only, 0.64 GB) on a GPU machine: the performer's expression, blinks, mouth and head turns are carried to the still's face, frame by frame,...

- Source: ops.py (OPS['video.portrait_animate'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: facial reenactment, portrait animation, talking portrait, transfer expressions, video.portrait_animate, 肖像驱动, 表情迁移

## Guidance

Makes one still face perform a filmed performance, with LivePortrait (MIT, its human weights only, 0.64 GB) on a GPU machine: the performer's expression, blinks, mouth and head turns are carried to the still's face, frame by frame, relative to the driving clip's first frame, and the face is pasted back into the still. Use it only with the documented consent of the person shown and of the performer; read the render-box-identity skill first. Faces are found with YuNet (MIT), never InsightFace. source is the still (one face seen from the front, its eyes open and its mouth closed work best; at most 1280 pixels on its long side, larger is shrunk), driving the performance clip (cut it to start on the performer's face at rest: every move is measured from that first frame; its sound, if any, is kept). motion: all (the default), expression (the face moves, the head stays), pose (the head moves, the face stays), lips or eyes. strength 0 to 1.5 (default 1) scales every move. Writes out/animated.mp4 (the still's size, the driver's frame rate and length), out/face.mp4 (the 512 square face crop the model drew), out/report.json and out/metrics.json, whose checks are measured on the frames written: identity_cosine (SFace, the median over every fifth frame against the still; blocker under 0.6), expression_error (each move of mouth, eyes, brows, smile, turn and nod read back with MediaPipe against the driver's, as a share of the move's range; blocker over 0.35) with expression_correlation (a warning under 0.6), flicker_levels (the face's brightness jumping between frames beyond the driver's own; blocker over 2 levels) and outside_face_unchanged (every pixel outside the pasted face is the still's own). On the 10 Dec bench (synthetic faces) they read 0.91, 0.17, 0.72, 0.96 and 0. Limits: the model draws the face at 512 pixels, so a face filling a large frame looks soft; the still shows one side of the head, so a turn far past it is invented and identity_cosine drops; the body, hair outside the face crop and background never move. At most max_frames frames (default 750, 30 s at 25 fps). Time on an L4: a 5 s driver at 512 pixels takes about 23 s a call warm; the first call on a fresh machine takes about 35 s, while the weights load from disk. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row video.portrait_animate: its guidance names MediaPipe
- uses [sface-2021dec](../tool/sface-2021dec.md) (`tool:sface-2021dec`): ops.py row video.portrait_animate: its guidance names SFace
- uses [yunet-2023mar](../tool/yunet-2023mar.md) (`tool:yunet-2023mar`): ops.py row video.portrait_animate: its guidance names YuNet

## Linked from

- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [LivePortrait](https://arxiv.org/html/2407.03168) · Reviewed 2026-12-12 · video.portrait_animate transfers motion from a driving clip to a still with LivePortrait. Secure permission for the source portrait and driving performance.
  **Limit** · The hosted ML recipe uses human weights and YuNet, excluding the InsightFace detector weights. Check the face boundary, shoulders and motion over time.
