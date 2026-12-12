# measure.visual

Render Box operation · `op:measure.visual`

Compares a candidate render with a reference: each of candidate and reference lists one video or the pictures in frame order, decoded at width x height (default 256 x 144).

- Source: ops.py (OPS['measure.visual'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.visual, perceptual similarity, visual difference, 视觉相似度

## Guidance

Compares a candidate render with a reference: each of candidate and reference lists one video or the pictures in frame order, decoded at width x height (default 256 x 144). noise lists a second render of the reference version: the double-render noise floor, so a pixel counts as changed only above pixel_threshold (default 10 of 255) and noise_margin (default 1.5) times that floor. expect same (the default) is the null test: no frame may change more than max_changed (default 0) of its pixels, and SSIM, PSNR and colour difference default to 0.99, 35 dB and 2. expect changed wants an edit to show (some frame changes more than min_changed, default 0.001), so a no-op scores 0. expect match grades likeness for inverse rendering: the score is the mean over frames of SSIM times one minus the colour difference over 30, so the reference itself scores 1. ids lists the reference's object-ID pass (flat colours) and edited the colours of the objects the edit names: a changed pixel on any other object is unexplained, and more than max_unexplained_px (default 0) in a frame fails. A candidate frame that is one flat colour where the reference has a picture fails. lanes picks per-frame readings from ssim, psnr, l2, delta_e (the default four), flip (NVIDIA FLIP, measured only where the image carries it), lpips (LPIPS v0.1 on AlexNet, BSD-2-Clause: a learned perceptual distance, 0 the same picture, about 0.1 a visible change; limit max_lpips) and dino (the cosine of DINOv2 ViT-S/14's image embeddings, Apache-2.0: 1 the same look, it holds through small moves and relights that sink SSIM, and drops when the subject, style or layout changes; limit min_dino); lpips and dino run only when named, and a learned similarity is a minor term beside the pixel lanes, never the only one. Each is a warning against its declared limit, else a reading. Writes out/metrics.json with per-frame stats, the noise floor and changed pixels by object, and out/heatmap.png of the worst frame (changed red, unexplained magenta). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.visual: writes out/metrics.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row measure.visual: writes out/heatmap.png

## Linked from

- [Rebuild a photo as readable Blender code](../method/rebuild-a-photo-as-readable-blender-code.md) (`method:rebuild-a-photo-as-readable-blender-code`) uses this
- [Swap a background through a green intermediate](../method/swap-backgrounds-through-a-green-intermediate.md) (`method:swap-backgrounds-through-a-green-intermediate`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-studio-anchors](../skill/render-studio-anchors.md) (`skill:render-studio-anchors`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [render-studio-storyboard](../skill/render-studio-storyboard.md) (`skill:render-studio-storyboard`) uses this
- [dinov2-small](../tool/dinov2-small.md) (`tool:dinov2-small`) uses this
- [lpips-alex-lin](../tool/lpips-alex-lin.md) (`tool:lpips-alex-lin`) uses this
- [torchvision-alexnet](../tool/torchvision-alexnet.md) (`tool:torchvision-alexnet`) uses this
- [Blender reference visual-match checklist (8 of 10 categories)](../verifier/blender-reference-visual-match-checklist.md) (`verifier:blender-reference-visual-match-checklist`) alternative to this
- [Pixel compare of two live WebGL pages under a held frame loop](../verifier/held-frame-loop-pixel-compare.md) (`verifier:held-frame-loop-pixel-compare`) alternative to this
- [SSIM](../verifier/ssim.md) (`verifier:ssim`) alternative to this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [NVIDIA FLIP evaluation implementation](https://github.com/NVlabs/flip) · Reviewed 2026-12-12 · measure.visual defines an optional flip lane for mean FLIP error on low-dynamic-range frames. max_flip sets a warning limit when the evaluator is present.
  **Limit** · The documented images omit flip_evaluator. A requested lane then reports not_measured. Other visual checks can still run.
- [Wang et al. structural similarity paper](https://www.cns.nyu.edu/pub/lcv/wang03-reprint.pdf) · Reviewed 2026-12-12 · measure.visual computes block SSIM on luminance. With expect set to match, it combines a nonnegative structural score with a CIE76 color penalty and averages over frames.
  **Limit** · The block implementation and composite match score are local choices. A threshold from a different SSIM implementation needs recalibration.
- [Learned perceptual image patch similarity paper](https://arxiv.org/abs/1801.03924) · Reviewed 2026-12-12 · measure.visual can compare reference and candidate frames using LPIPS v0.1 on AlexNet. Lower distance indicates greater similarity and max_lpips can flag a large frame error.
  **Limit** · The optional weights must be present. Human patch judgments in the paper cannot set a universal threshold for a whole rendered shot.
- [DINOv2 visual representation paper](https://arxiv.org/abs/2304.07193) · Reviewed 2026-12-12 · measure.visual can compare DINOv2 ViT-S/14 image embeddings by cosine similarity. min_dino can warn on a low similarity frame.
  **Limit** · This optional representation can miss local pixel changes. Downstream benchmark results do not certify an edit or establish identity.
