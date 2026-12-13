# image.inpaint

Render Box operation · `op:image.inpaint`

Removes what a mask marks from a picture and fills the hole with LaMa (Apache-2.0), on CPU.

- Source: ops.py (OPS['image.inpaint'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fill missing pixels, image.inpaint, object removal, 图像修复

## Guidance

Removes what a mask marks from a picture and fills the hole with LaMa (Apache-2.0), on CPU. mask is the picture's size, white on what to remove (image.segment makes one); it is grown by grow pixels (default 4). Writes out/filled.png, every pixel outside the grown mask unchanged, and out/report.json. The model draws 512 pixels across the hole's surroundings: a hole over about 250 pixels wide is drawn smaller and enlarged, so it looks soft. The fill is invented. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [LaMa paper](https://arxiv.org/abs/2109.07161) · Reviewed 2026-12-12 · For image.inpaint, vary mask width and repetitive structure on pristine images with hidden reference pixels.
  **Limit** · Plausible fills can differ from the original. Check edits outside the mask and conduct blinded review inside it.
- [Carve LaMa FP32 ONNX model file and SHA-256](https://huggingface.co/Carve/LaMa-ONNX/blob/main/lama_fp32.onnx) · Reviewed 2026-12-12 · image.inpaint uses the FP32 ONNX file whose published SHA-256 matches the worker recipe. A same-size mask marks holes above 127 and grow defaults to four pixels before local crop inference.
  **Limit** · The recipe pins the file independently of the moving model page. The model must be present on the worker, and inferred fill cannot establish what was hidden.
