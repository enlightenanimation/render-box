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

Restores and enlarges a clip with SeedVR2 3B (Apache-2.0), on a GPU machine only: the call waits in line until one is free. height is the short side asked for (default 1080). Writes out/upscaled.mp4 (the sound is kept) and out/report.json. It invents detail, so never use the result as evidence of what a camera saw, and compare faces and lettering with the source. About 5 s a 1080p frame, so send short shots. At most max_frames frames (default 240; 600 at 1080, 150 at 2160). This image's default video is H.264 (x264) with AAC in MP4. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [Upscale a plate in temporal windows, then join](../method/upscale-a-plate-in-temporal-windows-then-join.md) (`method:upscale-a-plate-in-temporal-windows-then-join`) alternative to this
- [ReCaVSR](../model/recavsr.md) (`model:recavsr`) alternative to this
- [ComfyUI-Tessera](../repo/hashu786--comfyui-tessera.md) (`repo:hashu786/comfyui-tessera`) alternative to this
- [DeltaSR](../repo/taruntomar122--deltasr.md) (`repo:taruntomar122/deltasr`) alternative to this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
