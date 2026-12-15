# image.lift_to_splat

Render Box operation · `op:image.lift_to_splat`

Turns a still and its depth into Gaussian splats, one flat splat a pixel with the picture's own colour, seen from the camera that took it (the lift from WorldGen, Apache-2.0; no weights of its own).

- Source: ops.py (OPS['image.lift_to_splat'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: image.lift_to_splat, photo to splats, single image splat, 单图高斯重建

## Guidance

Turns a still and its depth into Gaussian splats, one flat splat a pixel with the picture's own colour, seen from the camera that took it (the lift from WorldGen, Apache-2.0; no weights of its own). geometry is out/geometry.npz from image.geometry on the same image: its metric depth and camera are used as they are. Without it the depth comes from Depth Anything V2 Small, which knows no scale or camera, so depth_scale (the distance in metres of the nearest part of the picture) and fov_x_deg are then required. The picture is shrunk to max_side pixels on its long side first (default 1024: 786,432 splats and 53 MB for a 4:3 picture, fewer where it has no depth). Writes out/splats.ply (the 3D Gaussian splatting layout; name it in blender.render's splats) and out/report.json, whose camera (at the origin, rotation 90, 0, 0 degrees, sensor fit horizontal, fov_x_deg, shift) sees the splats as the picture; x right, y forward, z up, in metres. projection: perspective (the default) only: an equirectangular panorama is refused EQUIRECT_DEPTH_UNAVAILABLE, since no depth model here reads one. Splats carry the picture's lighting and nothing it hides: move the camera far and holes show. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for one still and its depth as splats. Not for splats from many views: use splat.train.

## Choice

- Best for: one still and its depth as splats
- Not for: splats from many views
- Instead: `splat.train`
- Costs: cpu on g4, l4, start 45.0 s, 11.1 s per call (estimate), 2.0 GiB VRAM
- Limits: an equirectangular panorama is refused EQUIRECT_DEPTH_UNAVAILABLE, since no depth model here reads one; each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['image.lift_to_splat'] guidance
- Evidence (costs, estimate): an estimate from live 12-10 on an L4 (the row's class is unmeasured): 786,432 splats (53 MB) from a 1024x768 still in 1.1 s with image.geometry's file, 11.1 s w
- Evidence (limits, row): ops.py OPS['image.lift_to_splat'] params and guidance
- Evidence (instead, row): ops.py OPS['splat.train'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [depth-anything-v2-small](../tool/depth-anything-v2-small.md) (`tool:depth-anything-v2-small`): ops.py row image.lift_to_splat: its guidance names Depth Anything V2 Small

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [WorldGen RGB-D conversion to Gaussian splats](https://github.com/ZiYang-xie/WorldGen/blob/main/src/worldgen/utils/splat_utils.py) · Reviewed 2026-12-12 · image.lift_to_splat adapts convert_rgbd_to_gs to a perspective camera. It places one flat splat per valid depth pixel, uses depth over focal length for spread, stores logit opacity and changes to Z-up coordinates.
  **Limit** · The wrapper rejects equirect projection. Supply geometry for the same image or provide depth_scale and fov_x_deg for relative depth. Hidden surfaces remain unknown.
- [Depth Anything V2 relative depth paper](https://arxiv.org/abs/2406.09414) · Reviewed 2026-12-12 · image.lift_to_splat uses Depth Anything V2 Small for relative depth when no geometry input is supplied. The caller establishes near distance with depth_scale and supplies fov_x_deg.
  **Limit** · Relative depth lacks an absolute distance anchor. Published depth benchmarks cannot measure the scale of this reconstruction.
- [3D Gaussian Splatting radiance field paper](https://arxiv.org/abs/2308.04079) · Reviewed 2026-12-12 · image.lift_to_splat writes a 3D Gaussian PLY with position, orientation, scale, opacity and constant color coefficients. The paper provides context for this representation.
  **Limit** · The worker lifts one view directly. It performs no multiview optimization or density refinement, so paper quality and speed results do not transfer.
