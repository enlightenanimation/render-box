# video.reframe

Render Box operation · `op:video.reframe`

Turns wide footage into a vertical post by following the speaker's face: aspect 9:16 (default), 4:5 or 1:1, height the output's height in pixels (default 1920).

- Source: ops.py (OPS['video.reframe'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.reframe, 竖屏重构图

## Guidance

Turns wide footage into a vertical post by following the speaker's face: aspect 9:16 (default), 4:5 or 1:1, height the output's height in pixels (default 1920). YuNet (MIT, already in the image) finds the largest face on every frame of at most 3600 frames, our own code solves the crop path and FFmpeg crops and scales; no new weights. The crop holds still until the face leaves a band of deadband of the frame's width (default 0.05), then follows, low-passed over smooth_s seconds (default 1); a jump of the face by a quarter of the frame is read as a cut and the crop starts again there instead of panning; a frame with no face holds the last one. Writes out/reframed.mp4 (the source's sound kept), out/crop_path.json (crop [width, height] and x, y for every frame) and out/report.json: frames_without_subject, largest_jump_px and subject_off_centre_frames (frames whose face left the middle 60% of the crop; aim 0). To change the framing, edit crop_path.json and pass it as path: the call renders it without solving. Reframe before captions, so text sits on the final frame; with two speakers cut between them, the crop follows only the largest face. Rotation metadata is not read. safe_zone (reels, shorts, tiktok, pinterest or generic_9x16: measure.layout's table, worker/safe_zones.json) adds the frames where the followed face lands under that platform's own buttons or caption. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for wide footage to vertical, following the face. Not for plain scaling: use media.transcode.

## Choice

- Best for: wide footage to vertical, following the face
- Not for: plain scaling
- Instead: `media.transcode`
- Costs: cpu on cpu, start 45.0 s, 0.05 s per frame (estimate)
- Limits: YuNet (MIT, already in the image) finds the largest face on every frame of at most 3600 frames, our own code solves the crop path and FFmpeg; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Model: YuNet
- Evidence (best_for, row): ops.py OPS['video.reframe'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one YuNet pass on a 640 px frame and one FFmpeg crop and encode; untimed until an image build
- Evidence (limits, row): ops.py OPS['video.reframe'] params and guidance
- Evidence (instead, row): ops.py OPS['media.transcode'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row video.reframe: its guidance names ffmpeg
- uses [yunet-2023mar](../tool/yunet-2023mar.md) (`tool:yunet-2023mar`): ops.py row video.reframe: its guidance names YuNet

## Linked from

- [render-box-broll-and-plates](../skill/render-box-broll-and-plates.md) (`skill:render-box-broll-and-plates`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenCV FaceDetectorYN (YuNet)](https://docs.opencv.org/4.x/df/d20/classcv_1_1FaceDetectorYN.html) · Reviewed 2026-12-13 · video.reframe finds the largest face on every frame with YuNet, solves a smoothed crop path and crops with FFmpeg.
  **Limit** · It follows one face, the largest: with two speakers or no visible face the crop holds or centres, so check crop_path.json before posting.
