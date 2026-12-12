# video.mocap

Render Box operation · `op:video.mocap`

Reads one person's body motion from footage (video: one person, whole body in frame, a still camera) with MoCapAnything V2 (MIT), on a GPU machine: the subject is matted (BiRefNet lite, MIT), cropped and read by DINOv2-L (Apache-2.0),...

- Source: ops.py (OPS['video.mocap'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: body mocap, motion capture, video to BVH, video.mocap, 动作捕捉

## Guidance

Reads one person's body motion from footage (video: one person, whole body in frame, a still camera) with MoCapAnything V2 (MIT), on a GPU machine: the subject is matted (BiRefNet lite, MIT), cropped and read by DINOv2-L (Apache-2.0), and the model gives each joint of a 53-joint human skeleton (human.build's game_engine names: pelvis, spine_01..03, thigh_l, calf_l, foot_l, ball_l, upperarm_l, hand_l, fingers) its rotation every frame at 30 fps, at most max_seconds (default and most 10 s). Writes out/<name>.bvh (name defaults to mocap; Y up, metres), out/motion.json (render.motion.v1 for measure.motion) and out/report.json. Before they are written, motion.retarget's clean-up runs on the read motion (a 3 Hz low-pass, the feet put on the ground, each plant held by leg IK). The root travels as the subject's box moves in a still camera of hfov_deg (default 60): across from the box's middle, depth from hip-to-ankle scale when legs are seen in at least half the frames, otherwise from box height. The report's travel_depth_from names legs or box. travel in_place keeps the root still. Then the motion is checked, and refused by name when it fails: MOCAP_REPROJECTION_HIGH (the skeleton, seen by the best weak-perspective camera each frame, misses MediaPipe's body landmarks by more than 12 per cent of the body's height, median), MOCAP_FOOT_SLIDE_HIGH (a planted foot, within 5 cm of the ground and steady in height, slides more than 20 cm a second on average, measure.motion's skate), MOCAP_JOINT_LIMITS (over 2 per cent of joint-frames past a human range), MOCAP_NO_SUBJECT, MOCAP_NO_PERSON, MOCAP_CLIP_TOO_SHORT (under 8 frames). The report carries every number. figure: a .blend with one armature (human.build's): the BVH is put on it by motion.retarget's own Blender step, with options as that op's options file, and out/retarget/ holds its .blend, .glb, .curves.jsonl and report. A moving camera moves the figure, and a crouch reads as a step away. Time on an L4: 5 s of 1080p takes about 25 s a call warm (33 s with a figure); the first call on a fresh machine takes about 39 s, while the weights load from disk. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [birefnet-general-lite](../tool/birefnet-general-lite.md) (`tool:birefnet-general-lite`): ops.py row video.mocap: its guidance names BiRefNet lite
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row video.mocap: its guidance names Blender
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row video.mocap: its guidance names MediaPipe

## Linked from

- [MoCapAnything](../repo/phongdaot--mocapanything.md) (`repo:phongdaot/mocapanything`) part of this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Gong et al. on MoCapAnything V2](https://arxiv.org/abs/2604.28130) · Reviewed 2026-12-12 · video.mocap uses a skeleton-conditioned pose and rotation model on video sampled at 30 fps. The local path uses a defined human rig and caps the sequence at 301 frames.
  **Limit** · The worker uses a BiRefNet lite matte and its own projection, foot-slide and joint-range checks. The research scope of arbitrary skeletons does not imply a public custom-skeleton parameter.
- [MoCapAnything V2 author checkpoint card](https://huggingface.co/kehong/MoCapAnythingV2-weights) · Reviewed 2026-12-12 · video.mocap pins video2pos2rot_epoch60.pt locally. Review hfov_deg, travel and max_seconds before interpreting an optional figure retarget.
  **Limit** · The checkpoint alone omits the local matting, feature extractor, rig and assessment pipeline. The card does not verify the bytes on a running worker.
