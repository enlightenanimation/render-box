# image.depth_layers

Render Box operation · `op:image.depth_layers`

Splits one flat picture (a comic panel, a painting, a poster) into 2 to 8 depth layers for a parallax move.

- Source: ops.py (OPS['image.depth_layers'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: 2.5D split, depth layers, image.depth_layers, parallax layers, 分层视差

## Guidance

Splits one flat picture (a comic panel, a painting, a poster) into 2 to 8 depth layers for a parallax move. depth is a grey picture of the same size, near is white (drawn by hand, or video.depth's out/depth.mkv frame); without it depth is estimated with Video Depth Anything Small (Apache-2.0), the model video.depth runs. The depth is cut into layers bands (default 4) by one-dimensional k-means started at equal-area cuts (evenly over the range when those repeat), so drawn planes (sky, hills, figure, foreground) fall into their own band; an empty band is dropped. Writes out/layer_00.png (the farthest) to out/layer_NN.png (the nearest), each RGBA: its own pixels exactly, plus its edge colours carried reveal pixels (default 24) under the nearer layers so a move shows no gap; layer_00 is a whole plate, the part nearer layers hide filled with LaMa (plate_fill lama, the default, the model image.inpaint runs) or with carried edge colours (edge). Also out/depth.png (16-bit) and out/report.json: each layer's depth range, share and invented pixels, and reassembled_max_abs_diff, the largest difference between the layers stacked back to front and the art, 0 when the split is exact. Every filled or carried pixel is invented. Best for flat art a camera must move through (motion comic, 2.5D poster). Not for a live-action shot: use video.depth with video.segment; not for one object's cut-out: use image.cutout. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for parallax depth layers cut from one flat picture. Not for depth for every frame of footage: use video.depth.

## Choice

- Best for: parallax depth layers cut from one flat picture
- Not for: depth for every frame of footage
- Instead: `video.depth`
- Costs: cpu on cpu, start 45.0 s, 1 s per image (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['image.depth_layers'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.depth_layers'] params and guidance
- Evidence (instead, row): ops.py OPS['video.depth'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [video-depth-anything-small](../tool/video-depth-anything-small.md) (`tool:video-depth-anything-small`): ops.py row image.depth_layers: its guidance names Video Depth Anything Small

## Linked from

- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Shih, Su, Kopf and Huang, 3D Photography using Context-aware Layered Depth Inpainting (CVPR 2020)](https://arxiv.org/abs/2004.04727) · Reviewed 2026-12-14 · image.depth_layers takes the paper's split of one picture at depth discontinuities into layers with the hidden part behind each edge filled, so a camera can move through a still.
  **Limit** · The paper builds a layered depth image for a photo and synthesises colour and depth behind edges; image.depth_layers keeps flat bands and fills only the back plate, so a large move can still show a carried edge.
- [Chen et al., Video Depth Anything (2025)](https://arxiv.org/abs/2501.12375) · Reviewed 2026-12-14 · image.depth_layers estimates a still's depth with Video Depth Anything Small (Apache-2.0), the same weights video.depth runs, when no depth picture is given.
  **Limit** · Depth is relative and learned from photographs and video; on flat-shaded or line art it can blur drawn planes, so a drawn or given depth picture is the surer input.
