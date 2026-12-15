# image.edit

Render Box operation · `op:image.edit`

Applies 1 to 32 deterministic edits in order to one picture (PNG, JPEG, WebP, BMP, GIF or TIFF) to out/edited.<ext> and out/edit.json.

- Source: ops.py (OPS['image.edit'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: edit pixels, image.edit, photo adjustments, 图像编辑

## Guidance

Applies 1 to 32 deterministic edits in order to one picture (PNG, JPEG, WebP, BMP, GIF or TIFF) to out/edited.<ext> and out/edit.json. Each entry of ops is a JSON object naming an op: crop {op:'crop', x, y, width, height}; resize {op:'resize', width, height, fit?:'contain'|'cover'|'fill'}; rotate {op:'rotate', angle}; flip {op:'flip', axis:'horizontal'|'vertical'}; grade {op:'grade', brightness?, contrast?, saturation?, sharpness?}; rect {op:'rect', x, y, width, height, fill?, stroke?, stroke_width?, radius?}; composite {op:'composite', image, x, y, width?, height?, opacity?}; text {op:'text', text, x, y, size?, color?, stroke_color?, stroke_width?, bg?, padding?, align?, max_width?}. Every overlay image named by composite must also be listed in overlays (each an input file). Uses DejaVu Sans Bold or Noto Sans CJK Bold when text contains CJK. Output is capped at 8192 px a side. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for 1 to 32 deterministic crops, resizes, overlays on one picture. Not for removing objects: use image.inpaint.

## Choice

- Best for: 1 to 32 deterministic crops, resizes, overlays on one picture
- Not for: removing objects
- Instead: `image.inpaint`
- Costs: cpu on cpu, start 45.0 s, 1 s per image (estimate)
- Limits: Applies 1 to 32 deterministic edits in order to one picture (PNG, JPEG, WebP, BMP, GIF or TIFF) to out/edited; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['image.edit'] guidance
- Evidence (costs, estimate): design estimate: deterministic Pillow edits, about one second
- Evidence (limits, row): ops.py OPS['image.edit'] params and guidance
- Evidence (instead, row): ops.py OPS['image.inpaint'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [Bracket image prompts with a leading medium clause and a closing lock](../method/bracket-image-prompts-with-a-medium-lock.md) (`method:bracket-image-prompts-with-a-medium-lock`) uses this
- [Write image-edit grade prompts as layered masks](../method/layered-mask-cinematic-grade-prompt.md) (`method:layered-mask-cinematic-grade-prompt`) uses this
- [Phrase same-place new-view edits as a description of the target view](../method/view-transform-edits-describe-the-target-view.md) (`method:view-transform-edits-describe-the-target-view`) uses this
- [pillow-lut-tools](../repo/homm--pillow-lut-tools.md) (`repo:homm/pillow-lut-tools`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-print-editorial](../skill/render-pipeline-print-editorial.md) (`skill:render-pipeline-print-editorial`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-storyboard](../skill/render-studio-storyboard.md) (`skill:render-studio-storyboard`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`) uses this
- [Constructivist poster](../style/art-nouveau-and-deco-poster--constructivist-poster.md) (`style:art-nouveau-and-deco-poster/constructivist-poster`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Set extension](../style/footage-with-vfx--set-extension.md) (`style:footage-with-vfx/set-extension`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Oil paint filter still](../style/hand-painted-3d--oil-paint-filter-still.md) (`style:hand-painted-3d/oil-paint-filter-still`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Medieval map](../style/illuminated-manuscript-and-gold-leaf--medieval-map.md) (`style:illuminated-manuscript-and-gold-leaf/medieval-map`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Oil and impasto](../style/painted-watercolour-and-matte--oil-and-impasto.md) (`style:painted-watercolour-and-matte/oil-and-impasto`) uses this
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Paste-up poster](../style/stencil-and-spray-paint--paste-up-poster.md) (`style:stencil-and-spray-paint/paste-up-poster`) uses this
- [Wildstyle piece](../style/stencil-and-spray-paint--wildstyle-piece.md) (`style:stencil-and-spray-paint/wildstyle-piece`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this
- [Surimono greeting print](../style/ukiyo-e-and-japanese-woodblock--surimono-greeting.md) (`style:ukiyo-e-and-japanese-woodblock/surimono-greeting`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow EXIF orientation, contain and fit operations](https://pillow.readthedocs.io/en/stable/reference/ImageOps.html) · Reviewed 2026-12-12 · image.edit applies EXIF orientation before 1 to 32 ordered steps. Resize uses Lanczos with contain for aspect-preserving bounds, cover for a centered fit or fill for direct resampling.
  **Limit** · The default resize mode is fill. The centered cover crop has no subject detection, and later coordinates refer to the edited canvas.
