# image.watermark

Render Box operation · `op:image.watermark`

Puts an invisible watermark in one still with TrustMark (Adobe, MIT; variant Q, the publisher's ONNX encoder and decoder, 0.065 GB), on CPU, so the picture can later be recognised as yours after it is re-saved, compressed or resized.

- Source: ops.py (OPS['image.watermark'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.watermark, invisible watermark, provenance mark, 隐形水印

## Guidance

Puts an invisible watermark in one still with TrustMark (Adobe, MIT; variant Q, the publisher's ONNX encoder and decoder, 0.065 GB), on CPU, so the picture can later be recognised as yours after it is re-saved, compressed or resized. image is one picture (PNG, JPEG, WebP, BMP or TIFF), 64 to 8192 px a side. The mark carries 61 bits: payload, 1 to 8 letters, digits, - or _ (a short label such as a release or a project code), or payload_bits, 1 to 61 zeros and ones (a hash prefix that points at a record you keep); one of the two. strength scales the mark (default 1.0, the publisher's; 0.2 to 2.0: lower is fainter and less robust). The whole picture carries it; a picture more than twice as long as it is wide carries it in its centre square, with a feathered edge. Alpha is kept (PNG, WebP). Writes out/marked.png (or .jpg / .webp by format, quality default 95) and out/watermark.json: payload, psnr_db (the mark's own cost against the input, about 48 dB at strength 1 on a busy 720p picture), and read_back, the payload read from the written file as it is, as a JPEG at quality 75 and at half size, with survives listing those that matched. A mark that does not read back from the written file fails the call, never a silent output: raise strength or give a larger, busier picture (flat colour carries little). Best for marking finished stills before they leave (posters, thumbnails, frames of a release). Not for signed provenance a viewer can check without you: the mark holds 61 bits and no signature, so pair it with a content credential; not for video, mark the stills you export. The weights are not in the image: a machine pulls them the first time (0.065 GB), and a service that has not mirrored them answers WEIGHTS_NOT_MIRRORED:trustmark-q. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for an invisible mark that survives re-saving a still. Not for signed provenance a viewer can check: use media.credentials.

## Choice

- Best for: an invisible mark that survives re-saving a still
- Not for: signed provenance a viewer can check
- Instead: `media.credentials`
- Costs: cpu on cpu, start 45.0 s, 3 s per image (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['image.watermark'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.watermark'] params and guidance
- Evidence (instead, row): ops.py OPS['media.credentials'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Linked from

- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [TrustMark README](https://github.com/adobe/trustmark) · Reviewed 2026-12-14 · image.watermark: watermark for arbitrary resolution images; variants; payload and error correction
  **Limit** · Robustness is traded against strength.
- [Unable to scan watermark via camera](https://github.com/adobe/trustmark/issues/21) · Reviewed 2026-12-14 · image.watermark: camera scanning failed while uploading the same image worked
  **Limit** · Robustness is traded against strength.
- [Is a pre-trained model available?](https://github.com/adobe/trustmark/issues/34) · Reviewed 2026-12-14 · image.watermark: models download on first use, not packaged
  **Limit** · Robustness is traded against strength.
