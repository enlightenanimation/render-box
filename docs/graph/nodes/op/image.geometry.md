# image.geometry

Render Box operation · `op:image.geometry`

Reads one still's 3D shape with MoGe-2 ViT-B (MIT, 0.42 GB of weights), on a GPU machine: metric depth (metres along the camera's axis), surface normals, which pixels have a depth (sky and anything at infinity do not) and the camera's...

- Source: ops.py (OPS['image.geometry'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: image to geometry, image.geometry, monocular geometry, 单目几何

## Guidance

Reads one still's 3D shape with MoGe-2 ViT-B (MIT, 0.42 GB of weights), on a GPU machine: metric depth (metres along the camera's axis), surface normals, which pixels have a depth (sky and anything at infinity do not) and the camera's field of view. Writes out/geometry.npz (depth, normal, mask and the 3x3 intrinsics in pixels, OpenCV's camera frame: x right, y down, z forward), out/depth.png (16-bit, 65535 is the report's depth_png_max_m), out/normals.png and out/report.json (fov_x_deg, fov_y_deg, the depth's range). fov_x_deg: the camera's horizontal field of view when you know it, so the depth is solved for that camera instead of a guessed one. Pass it whenever the camera is known: on ten photos of known lens (10 Dec) the guess was within 2 degrees at 93 degrees and within 10 at 65 to 74, but read 20 to 39 degrees too wide at 20 to 41, so a long lens always reads wide. resolution_level 0 to 9 (default 9) trades detail for speed. Feed out/geometry.npz with the same image to image.lift_to_splat. The depth's shape held (1.6 to 8 per cent from a rendered room's true depth once scaled) but its metres did not (that room read 3.5 to 5.4 times too near): check one known length before you build to it. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): ops.py row image.geometry: its guidance names OpenCV

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MoGe-2 paper](https://arxiv.org/abs/2507.02546) · Reviewed 2026-12-12 · For image.geometry, compare metric depth to calibrated surfaces and separately check normal angles and invalid regions.
  **Limit** · Scale fitting can hide errors in metric depth. Disclose which pixels were rejected and preserve absolute units.
- [MoGe-2 ViT-B normal model card](https://huggingface.co/Ruicheng/moge-2-vitb-normal) · Reviewed 2026-12-12 · image.geometry loads the ViT-B normal checkpoint and passes resolution_level and optional fov_x_deg to MoGe-2. It records estimated depth, a validity mask, normals and camera intrinsics.
  **Limit** · A supplied field of view constrains the estimate. Single-image geometry still needs independent scale and camera checks.
