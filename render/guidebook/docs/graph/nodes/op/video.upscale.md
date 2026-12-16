# video.upscale

Render Box operation · `op:video.upscale`

Restores and enlarges a clip with SeedVR2 3B (Apache-2.0), on a GPU machine only: the call waits in line until one is free.

- Source: ops.py (OPS['video.upscale'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: increase video resolution, video upscaling, video.upscale, 视频超分辨率

## Guidance

Restores and enlarges a clip with SeedVR2 3B (Apache-2.0), on a GPU machine only: the call waits in line until one is free. height is the short side asked for (default 1080). Writes out/upscaled.mp4 (the sound is kept) and out/report.json with flicker (brightness change between neighbouring frames, source against output, and steady true or false). It invents detail, so never use the result as evidence of what a camera saw, and compare faces and lettering with the source. About 5 s a 1080p frame, so send short shots. At most max_frames frames (default 240; 600 at 1080, 150 at 2160). This image's default video is H.264 (x264) with AAC in MP4. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for restoring and enlarging a clip, GPU only. Not for faces only: use video.face_restore.

## Choice

- Best for: restoring and enlarging a clip, GPU only
- Not for: faces only
- Instead: `video.face_restore`
- Costs: cpu on g4, l4, start 45.0 s, 165.0 s per input_second (measured), 16 GiB VRAM
- Limits: At most max_frames frames (default 240; wall 3600 s
- Model: SeedVR2 3B
- Evidence (best_for, row): ops.py OPS['video.upscale'] guidance
- Evidence (costs, farm): live 12-01 on one L4 (with 3XL's 16 vCPU): 30 frames of 360p to 1080p in 208 s on a machine just made; to 720p about half
- Evidence (limits, row): ops.py OPS['video.upscale'] params and guidance
- Evidence (instead, row): ops.py OPS['video.face_restore'] guidance
- Empty for want of evidence: practitioner_link

## Linked from

- [Upscale a plate in temporal windows, then join](../method/upscale-a-plate-in-temporal-windows-then-join.md) (`method:upscale-a-plate-in-temporal-windows-then-join`) alternative to this
- [ReCaVSR](../model/recavsr.md) (`model:recavsr`) alternative to this
- [ComfyUI-Tessera](../repo/hashu786--comfyui-tessera.md) (`repo:hashu786/comfyui-tessera`) alternative to this
- [DeltaSR](../repo/taruntomar122--deltasr.md) (`repo:taruntomar122/deltasr`) alternative to this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-shots-from-storyboard](../skill/render-box-shots-from-storyboard.md) (`skill:render-box-shots-from-storyboard`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SeedVR2 paper](https://arxiv.org/abs/2506.05301) · Reviewed 2026-12-12 · For video.upscale, downsample known high-resolution footage and compare restored output with the original and a fixed resize baseline.
  **Limit** · Inspect text, texture drift and invented detail. This restoration paper leaves checkpoint size and latency on the target worker to be verified separately.
