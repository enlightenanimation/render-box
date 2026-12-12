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

Applies 1 to 32 deterministic edits in order to one picture (PNG, JPEG, WebP, BMP, GIF or TIFF) to out/edited.<ext> and out/edit.json. Each entry of ops is a JSON object naming an op: crop {op:'crop', x, y, width, height}; resize {op:'resize', width, height, fit?:'contain'|'cover'|'fill'}; rotate {op:'rotate', angle}; flip {op:'flip', axis:'horizontal'|'vertical'}; grade {op:'grade', brightness?, contrast?, saturation?, sharpness?}; rect {op:'rect', x, y, width, height, fill?, stroke?, stroke_width?, radius?}; composite {op:'composite', image, x, y, width?, height?, opacity?}; text {op:'text', text, x, y, size?, color?, stroke_color?, stroke_width?, bg?, padding?, align?, max_width?}. Every overlay image named by composite must also be listed in overlays (each an input file). Uses DejaVu Sans Bold or Noto Sans CJK Bold when text contains CJK. Output is capped at 8192 px a side. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [Bracket image prompts with a leading medium clause and a closing lock](../method/bracket-image-prompts-with-a-medium-lock.md) (`method:bracket-image-prompts-with-a-medium-lock`) uses this
- [Write image-edit grade prompts as layered masks](../method/layered-mask-cinematic-grade-prompt.md) (`method:layered-mask-cinematic-grade-prompt`) uses this
- [Phrase same-place new-view edits as a description of the target view](../method/view-transform-edits-describe-the-target-view.md) (`method:view-transform-edits-describe-the-target-view`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow EXIF orientation, contain and fit operations](https://pillow.readthedocs.io/en/stable/reference/ImageOps.html) · Reviewed 2026-12-12 · image.edit applies EXIF orientation before 1 to 32 ordered steps. Resize uses Lanczos with contain for aspect-preserving bounds, cover for a centered fit or fill for direct resampling.
  **Limit** · The default resize mode is fill. The centered cover crop has no subject detection, and later coordinates refer to the edited canvas.
