# image.remove_background

Render Box operation · `op:image.remove_background`

Background removal with rembg: BiRefNet general (default, best edges), BiRefNet lite (faster), IS-Net or U2-Net.

- Source: ops.py (OPS['image.remove_background'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: background removal, image.remove_background, remove background, 去背景, 去除背景
- 'background removal' also names, in rank order: `method:cut-out-a-subject-with-an-image-model-then-clean-the-alpha-edge`

## Guidance

Background removal with rembg: BiRefNet general (default, best edges), BiRefNet lite (faster), IS-Net or U2-Net. Writes out/cutout.png (RGBA) and out/mask.png; alpha_matting refines hair and fur edges. For several images or clips, open a session of this op (op_family = the op's name): it loads the models once and each session call names its own inputs and params; close it as soon as you are done, since a session bills each second it is held. The loaded scene, or the loaded models, stay warm on their machine after a call: the next call of the same scene or models from the same workspace starts there, skipping the load, and a call's items (a long frame range is split into items) go through it one after another, so each machine the call uses loads it once. It stays warm 60 seconds after a call; where the call's limits take keep_warm_s it sets that time, 0 to 900, 0 for none (each call then loads it again), and the latest any call asked for wins. A warm one is released first when every machine is taken and a job waits for one. The result's warm field says what was loaded, reused and kept until when. With keep_warm_s 0, nothing is kept warm and a call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for cutting a subject out of a still. Not for a whole clip: use video.remove_background.

## Choice

- Best for: cutting a subject out of a still
- Not for: a whole clip
- Instead: `video.remove_background`
- Costs: cpu on cpu, start 45.0 s, 10 s per image (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 900 s
- Model: BiRefNet general
- Evidence (best_for, row): ops.py OPS['image.remove_background'] guidance
- Evidence (costs, estimate): design estimate for BiRefNet general at 1024 px on 16 vCPU / 32 GiB (the one-class study); lite and isnet are faster
- Evidence (limits, row): ops.py OPS['image.remove_background'] params and guidance
- Evidence (instead, row): ops.py OPS['video.remove_background'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [birefnet-general](../tool/birefnet-general.md) (`tool:birefnet-general`): ops.py row image.remove_background: its guidance names BiRefNet general
- uses [birefnet-general-lite](../tool/birefnet-general-lite.md) (`tool:birefnet-general-lite`): ops.py row image.remove_background: its guidance names BiRefNet lite
- uses [rembg](../tool/rembg.md) (`tool:rembg`): ops.py row image.remove_background: its guidance names rembg
- uses [rembg-isnet-general-use](../tool/rembg-isnet-general-use.md) (`tool:rembg-isnet-general-use`): ops.py row image.remove_background: its guidance names IS-Net
- uses [rembg-u2net](../tool/rembg-u2net.md) (`tool:rembg-u2net`): ops.py row image.remove_background: its guidance names U2-Net

## Linked from

- [Replace a banned object with the wanted camera move](../method/replace-a-banned-object-with-the-wanted-camera-move.md) (`method:replace-a-banned-object-with-the-wanted-camera-move`) uses this
- [Swap a background through a green intermediate](../method/swap-backgrounds-through-a-green-intermediate.md) (`method:swap-backgrounds-through-a-green-intermediate`) uses this
- [Game Assets Maker](../repo/hyhy111--game-assets-maker.md) (`repo:hyhy111/game-assets-maker`) uses this
- [ComfyUI-BEN3](../repo/yebisu0529-ship-it--comfyui-ben3.md) (`repo:yebisu0529-ship-it/comfyui-ben3`) alternative to this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`) uses this
- [E-commerce packshot](../style/high-key-studio-white--e-commerce-packshot.md) (`style:high-key-studio-white/e-commerce-packshot`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [BiRefNet paper](https://arxiv.org/abs/2401.03407) · Reviewed 2026-12-12 · For image.remove_background, retain the exact segmentation checkpoint, resize policy and any alpha refinement in the baseline.
  **Limit** · A binary foreground benchmark cannot establish the accuracy of fractional alpha on translucent hair. Compare against annotated alpha under identical processing.
- [MODNet paper](https://arxiv.org/abs/2011.11961) · Reviewed 2026-12-12 · For image.remove_background, use MODNet as an external portrait-matting comparison on the same authorized images. The optional local helper processes each frame separately.
  **Limit** · MODNet is unavailable as a model setting on this operation. Evaluate temporal stability and general-object performance separately.
- [rembg model selection and alpha matting](https://github.com/danielgatis/rembg) · Reviewed 2026-12-12 · image.remove_background defaults to birefnet-general and passes alpha_matting to rembg. It postprocesses the mask and exports both an RGBA cutout and its alpha mask.
  **Limit** · Only worker-approved model names are selectable. The larger upstream menu does not imply installed weights or proven hair detail.
