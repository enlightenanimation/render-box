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

Trains a scene's Gaussian splats from its pictures and solved cameras with Brush 0.3.0 (Apache-2.0) on the L4, a declared long job (Bell, 10 Dec 2026): minutes, not seconds. cameras is out/cameras.json from video.camera_solve, and the pictures are the ones it solved: either frames (8 to 600 stills, in its order) or video (the same clip). points (optional) is a starting point cloud, a .ply of x, y, z with red, green, blue: start from one when you have it (at 7,000 steps it gave 28.9 dB against 26.3 from a random start). Lens distortion (k1) is removed before training, and each picture is shrunk to max_side pixels (default 1280). One picture in every holdout_every (default 8) is held out, never trained on, and the trained splats are rendered from its camera and compared: the call is refused SPLAT_TRAIN_UNRELIABLE when held-out PSNR is below min_psnr (default 22 dB) or SSIM below min_ssim (default 0.70), because a splat set that cannot draw a view it was not shown will not hold up when the camera moves. steps (default 7,000, at most 30,000): on a rendered room 7,000 gave 28.9 dB and SSIM 0.94 in 77 s, 12,000 33.8 dB in 133 s, 30,000 38.4 dB in 335 s; pass a longer wall for more. Writes out/splats.ply (the 3D Gaussian splatting layout, in video.camera_solve's world: name it in blender.render's splats, where it renders from the same cameras), out/preview.png (held-out pictures above their renders) and out/metrics.json. In blender.render, set the view transform to Standard to see the splats' own colours. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row splat.train: writes out/metrics.json
- uses [PLY](../format/ply.md) (`format:ply`): ops.py row splat.train: writes out/splats.ply
- uses [PNG](../format/png.md) (`format:png`): ops.py row splat.train: writes out/preview.png

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [3D Gaussian Splatting paper and project](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/) · Reviewed 2026-12-12 · splat.train uses Brush on a GPU. Fix steps and holdout_every, then compare validation views excluded from training. The paper describes the underlying representation.
  **Limit** · Validation images may have influenced camera solving or initial points. Isolate those stages for a strict holdout. Assess Brush performance and licensing separately.
