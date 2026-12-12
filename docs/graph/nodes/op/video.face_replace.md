# video.face_replace

Render Box operation · `op:video.face_replace`

Replaces one person's face in one shot with an approved donor plate, on CPU.

- Source: ops.py (OPS['video.face_replace'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: donor face, face replacement, face swap, face swapping, faceswap, facial compositing, swap faces, video.face_replace, 人脸替换, 换脸

## Guidance

Replaces one person's face in one shot with an approved donor plate, on CPU. Use it only with the documented consent of the person whose face is used (the donor) and of the person replaced; read the render-box-identity skill first. Inputs: video (the shot), donor (a still or a clip of the cleared face, front on and evenly lit) and, optionally, occlusion (video.segment's out/mask_NN.mp4 of a hand or object that must stay in front, aligned to start). MediaPipe Face Landmarker tracks every face: out/track.json holds each face's 478 landmarks, box and yaw a frame under one id a person; the call replaces the track seen on most frames unless params.track names one from an earlier track.json. The donor is warped onto that track's landmarks and colour matched in Lab. Each output is separately editable: out/matte.mp4 (white is replaced) with out/matte.json (its erosion and feather), out/replacement.webm (the warped plate alone, VP9 with alpha), out/composite.mp4 (the shot with the plate composited; with the matte, .webm in VP9 on an image without x264) and out/report.json, whose outside_matte_max_abs_diff is 0: every pixel outside the matte is the decoded source's, unchanged (lossless adds out/composite.mkv, FFV1, and checks that again after the encode). To correct the matte, edit matte.mp4 and send it as edited_matte with replacement.webm as replacement and no donor: only the composite is rendered again, and a matte grown past the plate is cut back to it (matte.edited_pixels_beyond_plate). One shot a call: a person seen again after max_gap_s gets a new id, so identities do not survive a shot cut; cut the shot first, and send again only the shot you change. Limits, from a 1080p two-shot: a still plate cannot move its mouth or eyes, so in a close-up the result reads as a mask; past a turn of about 45 degrees only a cheek patch is replaced; faces under about a tenth of the frame height are found by the tile sweep (tile_px, 0 turns it off, else at least 160). At most max_frames frames from start (default 300); a call whose raw frames would need over 64 GiB of scratch disk is refused, so lower max_frames or max_side for long 4K shots. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row video.face_replace: writes out/track.json
- uses [MP4](../format/mp4.md) (`format:mp4`): ops.py row video.face_replace: writes out/matte.mp4
- uses [webm](../format/webm.md) (`format:webm`): ops.py row video.face_replace: writes out/matte.webm
- uses [face_landmarker.task](../tool/face-landmarker-task.md) (`tool:face-landmarker-task`): ops.py row video.face_replace: its guidance names Face Landmarker
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row video.face_replace: its guidance names MediaPipe

## Linked from

- [MiniMax-H3 Character Swap LoRA](../model/akatz-ai--minimax-h3-character-swap-lora.md) (`model:akatz-ai/minimax-h3-character-swap-lora`) alternative to this
- [MoCha (Wan 2.1)](../model/mocha.md) (`model:mocha`) alternative to this
- [render-box](../skill/render-box.md) (`skill:render-box`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Real-time Facial Surface Geometry from Monocular Video on Mobile GPUs](https://arxiv.org/pdf/1907.06724) · Reviewed 2026-12-12 · video.face_replace — Landmarks provide geometry for a donor warp. The paper discusses temporal jitter and the worker exposes smoothing and track selection.
  **Limit** · Obtain documented consent from the donor and the person being replaced. Check the selected face track, warped features, matte edges, occlusion and temporal alignment.
- [MediaPipe Face Landmarker output contract](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker) · Reviewed 2026-12-12 · video.face_replace — The current upstream API exposes 478 normalized landmarks per detected face. The adapter uses tracked landmarks for geometric fitting.
  **Limit** · Upstream blendshape or transformation output availability does not imply an exposed generation or recognition control. Inspect the chosen track on multi-person shots.
