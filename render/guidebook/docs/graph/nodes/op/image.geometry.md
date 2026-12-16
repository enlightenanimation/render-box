# image.geometry

Render Box operation · `op:image.geometry`

Reads one still's 3D shape on a GPU machine with Depth Anything 3 Base (Apache-2.0, 0.54 GB) for the depth's shape and the camera, scaled to metres by Metric Video Depth Anything Small (Apache-2.0, 0.12 GB; the median ratio of the two...

- Source: ops.py (OPS['image.geometry'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: image to geometry, image.geometry, monocular geometry, 单目几何

## Guidance

Reads one still's 3D shape on a GPU machine with Depth Anything 3 Base (Apache-2.0, 0.54 GB) for the depth's shape and the camera, scaled to metres by Metric Video Depth Anything Small (Apache-2.0, 0.12 GB; the median ratio of the two depths, the report's metric_scale): metric depth (metres along the camera's axis), surface normals (from the point map), which pixels have a depth and the camera's field of view. Writes out/geometry.npz (depth, normal, mask and the 3x3 intrinsics in pixels, OpenCV's camera frame: x right, y down, z forward), out/depth.png (16-bit, 65535 is the report's depth_png_max_m), out/normals.png and out/report.json (fov_x_deg, fov_y_deg, model_fov_x_deg, the depth's range). fov_x_deg: the camera's horizontal field of view when you know it; it sets the intrinsics written (the model's own estimate stays in the report as model_fov_x_deg). Pass it whenever the camera is known. resolution_level 0 to 9 (default 9) sets the model's working size, 252 + 28 x level pixels on the long side, trading detail for speed. Feed out/geometry.npz with the same image to image.lift_to_splat. The metres are a learned estimate: check one known length before you build to it. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for metric depth and normals of one still. Not for a clip's depth: use video.depth.

## Choice

- Best for: metric depth and normals of one still
- Not for: a clip's depth
- Instead: `video.depth`
- Costs: cpu on g4, l4, start 45.0 s, 8.2 s per call (estimate), 2.0 GiB VRAM
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 600 s
- Model: Depth Anything 3 Base
- Evidence (best_for, row): ops.py OPS['image.geometry'] guidance
- Evidence (costs, estimate): design estimate for Depth Anything 3 Base, not yet measured (the 12-10 L4 timing was MoGe-2's, removed 14 Dec 2026)
- Evidence (limits, row): ops.py OPS['image.geometry'] params and guidance
- Evidence (instead, row): ops.py OPS['video.depth'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): ops.py row image.geometry: its guidance names OpenCV
- uses [video-depth-anything-small](../tool/video-depth-anything-small.md) (`tool:video-depth-anything-small`): ops.py row image.geometry: its guidance names Video Depth Anything Small

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Point cloud look](../style/splat-and-scanned-reality--point-cloud-look.md) (`style:splat-and-scanned-reality/point-cloud-look`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Depth Anything 3 paper](https://arxiv.org/abs/2511.10647) · Reviewed 2026-12-14 · image.geometry runs DA3-BASE on one still for the depth's shape and the camera. The paper treats one image as the one-view case and predicts field of view with a small camera head.
  **Limit** · Compare metres with calibrated surfaces and separately check normals and invalid regions. Scale fitting can hide errors in metric depth.
- [DA3-BASE model card](https://huggingface.co/depth-anything/DA3-BASE) · Reviewed 2026-12-14 · image.geometry loads depth-anything/DA3-BASE and turns resolution_level into its working size; a given fov_x_deg sets the written intrinsics. It records depth, a validity mask, normals and camera intrinsics.
  **Limit** · The card lists relative depth and pose, not metric depth. Single-image geometry still needs independent scale and camera checks.
- [Video Depth Anything repository and metric models](https://github.com/DepthAnything/Video-Depth-Anything) · Reviewed 2026-12-14 · Metric Video Depth Anything Small sets the metres: the median ratio of its depth to DA3's scales the depth written.
  **Limit** · Its metric models were trained on Virtual KITTI and IRS. Check one known length before building to the metres.
