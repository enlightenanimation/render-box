# image.watermark_read

Render Box operation · `op:image.watermark_read`

Reads a TrustMark watermark (image.watermark's) from one still, on CPU, with the publisher's ONNX decoder.

- Source: ops.py (OPS['image.watermark_read'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.watermark_read, read a watermark, watermark detection, 水印读取

## Guidance

Reads a TrustMark watermark (image.watermark's) from one still, on CPU, with the publisher's ONNX decoder. image is one picture, 64 to 8192 px a side; the picture is read whole, or its centre square when it is more than twice as long as it is wide, as image.watermark marks it. Writes out/watermark.json: found (true only when TrustMark's error-correcting code checks), payload (the text) and payload_bits (all 61 bits; a shorter payload_bits mark is their first bits), both null when nothing is found. A crop that cuts away most of the marked area, a rotation or a heavy filter can lose the mark: found false then means not read, never proof that the picture was not marked. Best for checking that a still you marked still carries its mark after a platform re-encoded it. Not for finding marks of other systems: it reads only TrustMark. The weights are pulled on demand as image.watermark's (0.065 GB). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for reading back a still's invisible mark. Not for putting the mark in: use image.watermark.

## Choice

- Best for: reading back a still's invisible mark
- Not for: putting the mark in
- Instead: `image.watermark`
- Costs: cpu on cpu, start 45.0 s, 1 s per image (estimate)
- Limits: wall 300 s
- Evidence (best_for, row): ops.py OPS['image.watermark_read'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.watermark_read'] params and guidance
- Evidence (instead, row): ops.py OPS['image.watermark'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Linked from

- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [TrustMark README](https://github.com/adobe/trustmark) · Reviewed 2026-12-14 · image.watermark_read: decoder for TrustMark variants; configurable error correction
  **Limit** · A crop, rotation or heavy filter can lose the mark.
- [Unable to scan watermark via camera](https://github.com/adobe/trustmark/issues/21) · Reviewed 2026-12-14 · image.watermark_read: camera capture failed to decode
  **Limit** · A crop, rotation or heavy filter can lose the mark.
