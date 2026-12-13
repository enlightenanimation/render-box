# video.depth

Render Box operation · `op:video.depth`

Estimates relative depth for each frame of a clip with Video Depth Anything Small (Apache-2.0), steady over time, on CPU.

- Source: ops.py (OPS['video.depth'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: depth estimation, depth map, video.depth, 深度估计
- 'depth map' also names, in rank order: `method:render-offscreen-rgb-depth-and-segmentation-from-mujoco`

## Guidance

Estimates relative depth for each frame of a clip with Video Depth Anything Small (Apache-2.0), steady over time, on CPU. Writes out/depth.mkv (16-bit grey, lossless), out/depth.mp4 to look at (near is white; out/depth.webm on an image without x264) and out/report.json. Depth is relative over the whole clip, never metres. At most max_frames frames (default 120) and side pixels on the long side (default 1280). This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [video-depth-anything-small](../tool/video-depth-anything-small.md) (`tool:video-depth-anything-small`): ops.py row video.depth: its guidance names Video Depth Anything Small

## Linked from

- [Anchor relative depth to metric with sparse measurements](../method/anchor-relative-depth-to-metric-with-sparse-measurements.md) (`method:anchor-relative-depth-to-metric-with-sparse-measurements`) uses this
- [Depth Pro 2](../repo/apple-aiml-research--ml-depth-pro-2.md) (`repo:apple-aiml-research/ml-depth-pro-2`) alternative to this
- [GeoWizard](../repo/fuxiao0719--geowizard.md) (`repo:fuxiao0719/geowizard`) alternative to this
- [ViPE](../repo/nv-tlabs--vipe.md) (`repo:nv-tlabs/vipe`) alternative to this
- [VisionDepth3D](../repo/visiondepth--visiondepth3d.md) (`repo:visiondepth/visiondepth3d`) uses this
- [render-box-detect-track-depth](../skill/render-box-detect-track-depth.md) (`skill:render-box-detect-track-depth`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Video Depth Anything paper](https://arxiv.org/abs/2501.12375) · Reviewed 2026-12-12 · For video.depth, compare relative depth ordering against labeled pairs and measure drift on tracked surfaces.
  **Limit** · Framewise renormalization can conceal flicker. Relative depth results cannot justify claims about absolute distances.
