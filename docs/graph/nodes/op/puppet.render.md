# puppet.render

Render Box operation · `op:puppet.render`

A 2D cut-out puppet driven by the files the 3D figures use (worker/puppet.py's docstring).

- Source: ops.py (OPS['puppet.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: 2D puppetry, puppet animation, puppet.render, 木偶动画

## Guidance

A 2D cut-out puppet driven by the files the 3D figures use (worker/puppet.py's docstring). rig is render.puppet_rig.v1: size, fps, background (#rrggbb or a picture), px_per_m, ground_y and parts [{id, image, pivot (in its picture), at (in its parent's picture, or the frame), parent?, z?, rot?, scale?, sprites? {name: picture}, joint?, toward?, aim?, contact?, limits?}], with mouth {part, channel? (jawOpen), sprites [[sprite, from_value]]}, blink {part, sprite, channels?, above?} and follow (a motion joint the root part travels with). Every picture is one of the call's inputs. Drivers, each optional: curves (.curves.jsonl rows {part, ch: rot|x|y|scale|sprite, f, v}, linear between keys), motion (video.pose_track's, motion.match's or motion.retarget's motion.json, or a .bvh, seen from view front or side: a part with joint, toward and aim lies along that bone on screen) and face (a render.face_curves.v1 face.json from face.from_audio, so a voice moves the mouth, or from video.pose_track; face_start is the frame its first frame is on). audio is muxed in; frames defaults to the longest driver. Writes out/<name>.mp4 (name default puppet; .webm without H.264), out/motion.json (render.motion.v1: every pivot and contact point in metres, the parts' screen angles with their limits, for measure.motion) and out/report.json (what drove each part, the mouth sprite each frame, the first, middle and last frames' pixel SHA-256: the same inputs draw the same pixels). Save out/ in a world after each rig or curve edit and run world_render_diff on the clip to measure what the edit changed on screen. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [synctoon](../repo/automate-animation--synctoon.md) (`repo:automate-animation/synctoon`) alternative to this
- [Inochi2D](../repo/inochi2d--inochi2d.md) (`repo:inochi2d/inochi2d`) alternative to this
- [PSD2Live](../repo/tsunehimatoi--psd2live.md) (`repo:tsunehimatoi/psd2live`) alternative to this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [W3C CSS Transforms Level 1](https://www.w3.org/TR/css-transforms-1/) · Reviewed 2026-12-12 · For puppet.render, independently map each local pivot to its attachment in the parent image. Include scale and rotation before composing with the parent transform.
  **Limit** · CSS supplies the matrix convention for comparison. Check the rig’s axes, rotation signs and sprite timing even when the hinge stays connected.
- [Pillow inverse affine image transform](https://pillow.readthedocs.io/en/stable/reference/ImageTransform.html) · Reviewed 2026-12-12 · puppet.render inverts each part transform to sample its sprite with bicubic interpolation, then alpha-composites in z order. The rig defines parent pivots, and curves can control rotation and sprite swaps.
  **Limit** · Projection of motion onto a 2D rig cannot recover occluded body geometry. Sprite coverage and pivot placement still require authoring.
