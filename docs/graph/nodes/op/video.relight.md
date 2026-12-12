# video.relight

Render Box operation · `op:video.relight`

Adds one directional light to a clip from depth it estimates (Depth Anything V2 Small, Apache-2.0), on a GPU worker.

- Source: ops.py (OPS['video.relight'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: change lighting, video relighting, video.relight, 视频重打光
- 'video relighting' also names, in rank order: `repo:nv-tlabs/unirelight`

## Guidance

Adds one directional light to a clip from depth it estimates (Depth Anything V2 Small, Apache-2.0), on a GPU worker. azimuth (degrees, negative is from the left, default -45), elevation (default 25), the light's colour by kelvin (default 3200) or red, green and blue together, key (its strength, default 2) and ambient (how much of the original light stays, default 0.5). Writes out/relit.mp4 (the sound is kept), out/light.mp4 (the light alone, to composite yourself), out/depth.mp4 (near is white) and out/report.json. Limits: no cast shadows, and the light already in the picture stays, so it shapes and tints a shot rather than replacing its lighting; a flat wall gets no shape. For a scene you built in 3D, change its lamps and render again instead. At most max_frames frames (default 600). This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [depth-anything-v2-small](../tool/depth-anything-v2-small.md) (`tool:depth-anything-v2-small`): ops.py row video.relight: its guidance names Depth Anything V2 Small

## Linked from

- [Beeble](../project/beeble.md) (`project:beeble`) alternative to this
- [UniRelight](../repo/nv-tlabs--unirelight.md) (`repo:nv-tlabs/unirelight`) alternative to this
- [render-studio-lighting](../skill/render-studio-lighting.md) (`skill:render-studio-lighting`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Depth Anything V2](https://arxiv.org/html/2406.09414v2) · Reviewed 2026-12-12 · video.relight — The paper uses a synthetic-data teacher and pseudo-labelled real data for student depth models. The worker estimates depth with V2 Small and derives normals for one directional light.
  **Limit** · The hosted route requires an eligible GPU worker even though the light calculation runs on CPU. The original light remains and no cast shadows are added. Depth is uncalibrated.
- [Depth Anything V2 model-specific licences](https://github.com/DepthAnything/Depth-Anything-V2) · Reviewed 2026-12-12 · video.relight — The repository distinguishes Apache-2.0 Small from the noncommercial terms of Base, Large and Giant. The operation points to the Small directory.
  **Limit** · Check the exact downloaded revision and packaged files independently. Do not substitute a larger weights file on the strength of the code licence.
