# splat.train

Render Box operation · `op:splat.train`

Trains a scene's Gaussian splats from its pictures and solved cameras with Brush 0.3.0 (Apache-2.0) on the L4, a declared long job (Bell, 10 Dec 2026): minutes, not seconds.

- Source: ops.py (OPS['splat.train'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · l4
- Also called: multi view splats, splat.train, train Gaussian splats, 高斯泼溅训练

## Guidance

Trains a scene's Gaussian splats from its pictures and solved cameras with Brush 0.3.0 (Apache-2.0) on the L4, a declared long job (Bell, 10 Dec 2026): minutes, not seconds. cameras is out/cameras.json from video.camera_solve, and the pictures are the ones it solved: either frames (8 to 600 stills, in its order) or video (the same clip). points (optional) is a starting point cloud, a .ply of x, y, z with red, green, blue: start from one when you have it (at 7,000 steps it gave 28.9 dB against 26.3 from a random start). Lens distortion (k1) is removed before training, and each picture is shrunk to max_side pixels (default 1280). One picture in every holdout_every (default 8) is held out, never trained on, and the trained splats are rendered from its camera and compared: the call is refused SPLAT_TRAIN_UNRELIABLE when held-out PSNR is below min_psnr (default 22 dB) or SSIM below min_ssim (default 0.70), because a splat set that cannot draw a view it was not shown will not hold up when the camera moves. steps (default 7,000, at most 30,000): on a rendered room 7,000 gave 28.9 dB and SSIM 0.94 in 77 s, 12,000 33.8 dB in 133 s, 30,000 38.4 dB in 335 s; pass a longer wall for more. Writes out/splats.ply (the 3D Gaussian splatting layout, in video.camera_solve's world: name it in blender.render's splats, where it renders from the same cameras), out/preview.png (held-out pictures above their renders) and out/metrics.json. In blender.render, set the view transform to Standard to see the splats' own colours. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for Gaussian splats from pictures and cameras (long job). Not for one still: use image.lift_to_splat.

## Choice

- Best for: Gaussian splats from pictures and cameras (long job)
- Not for: one still
- Instead: `image.lift_to_splat`
- Costs: cpu on l4, start 45.0 s, 77 s per call (estimate), 8.0 GiB VRAM
- Limits: the call is refused SPLAT_TRAIN_UNRELIABLE when held-out PSNR is below min_psnr (default 22 dB) or SSIM below min_ssim (default 0; steps (default 7,000, at most 30,000); wall 3600 s
- Evidence (best_for, row): ops.py OPS['splat.train'] guidance
- Evidence (costs, estimate): an estimate from live 12-10 on an L4 (the row's class is unmeasured): 7,000 steps on 120 pictures at 960x540 in 76.6 s (6 s preparing, about 10 ms a step traini
- Evidence (limits, row): ops.py OPS['splat.train'] params and guidance
- Evidence (instead, row): ops.py OPS['image.lift_to_splat'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row splat.train: writes out/metrics.json
- uses [PLY](../format/ply.md) (`format:ply`): ops.py row splat.train: writes out/splats.ply
- uses [PNG](../format/png.md) (`format:png`): ops.py row splat.train: writes out/preview.png

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-museum-object-study](../skill/render-box-museum-object-study.md) (`skill:render-box-museum-object-study`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-sensor-simulation](../skill/render-box-sensor-simulation.md) (`skill:render-box-sensor-simulation`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Free-camera fly-through](../style/splat-and-scanned-reality--free-camera-fly-through.md) (`style:splat-and-scanned-reality/free-camera-fly-through`) uses this
- [Scan with CG added](../style/splat-and-scanned-reality--scan-with-cg-added.md) (`style:splat-and-scanned-reality/scan-with-cg-added`) uses this
- [Splat dissolve and transition](../style/splat-and-scanned-reality--splat-dissolve-and-transition.md) (`style:splat-and-scanned-reality/splat-dissolve-and-transition`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [3D Gaussian Splatting paper and project](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/) · Reviewed 2026-12-12 · splat.train uses Brush on a GPU. Fix steps and holdout_every, then compare validation views excluded from training. The paper describes the underlying representation.
  **Limit** · Validation images may have influenced camera solving or initial points. Isolate those stages for a strict holdout. Assess Brush performance and licensing separately.
