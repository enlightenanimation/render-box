# image.inpaint

Render Box operation · `op:image.inpaint`

Removes what a mask marks from a picture and fills the hole with LaMa (Apache-2.0), on CPU.

- Source: ops.py (OPS['image.inpaint'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fill missing pixels, image.inpaint, object removal, 图像修复
- 'object removal' also names, in rank order: `style:footage-with-vfx`, `skill:render-box-vfx-shot-on-footage`

## Guidance

Removes what a mask marks from a picture and fills the hole with LaMa (Apache-2.0), on CPU. mask is the picture's size, white on what to remove (image.segment makes one); it is grown by grow pixels (default 4). Writes out/filled.png, every pixel outside the grown mask unchanged, and out/report.json. The model draws 512 pixels across the hole's surroundings: a hole over about 250 pixels wide is drawn smaller and enlarged, so it looks soft. The fill is invented. One still only: to remove something from a shot use video.inpaint, never this on each frame. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for removing a masked object from a still. Not for a whole clip: use video.inpaint.

## Choice

- Best for: removing a masked object from a still
- Not for: a whole clip
- Instead: `video.inpaint`
- Costs: cpu on cpu, start 45.0 s, 15.0 s per image (measured)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Model: LaMa
- Evidence (best_for, row): ops.py OPS['image.inpaint'] guidance
- Evidence (costs, farm): live 12-01 on 3XL's 16 vCPU: one 720p picture in 15 s on a machine just made
- Evidence (limits, row): ops.py OPS['image.inpaint'] params and guidance
- Evidence (instead, row): ops.py OPS['video.inpaint'] guidance
- Empty for want of evidence: practitioner_link

## Linked from

- [MI-GAN](../repo/picsart-ai-research--mi-gan.md) (`repo:picsart-ai-research/mi-gan`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-box-worlds](../skill/render-box-worlds.md) (`skill:render-box-worlds`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Clean-up and removal](../style/footage-with-vfx--clean-up-and-removal.md) (`style:footage-with-vfx/clean-up-and-removal`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [LaMa paper](https://arxiv.org/abs/2109.07161) · Reviewed 2026-12-12 · For image.inpaint, vary mask width and repetitive structure on pristine images with hidden reference pixels.
  **Limit** · Plausible fills can differ from the original. Check edits outside the mask and conduct blinded review inside it.
- [Carve LaMa FP32 ONNX model file and SHA-256](https://huggingface.co/Carve/LaMa-ONNX/blob/main/lama_fp32.onnx) · Reviewed 2026-12-12 · image.inpaint uses the FP32 ONNX file whose published SHA-256 matches the worker recipe. A same-size mask marks holes above 127 and grow defaults to four pixels before local crop inference.
  **Limit** · The recipe pins the file independently of the moving model page. The model must be present on the worker, and inferred fill cannot establish what was hidden.
