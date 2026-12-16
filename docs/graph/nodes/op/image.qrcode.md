# image.qrcode

Render Box operation · `op:image.qrcode`

QR codes, one for each string of texts (1 to 256: links, card ids, a label's lot numbers; at most 2,953 bytes each), drawn with python-qrcode (lincolnloop, BSD-3-Clause) to out/qr/0001.png ... (box px a module, default 10, and a quiet...

- Source: ops.py (OPS['image.qrcode'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: card code, image.qrcode, label code, qr code, qrcode, scannable link, 二维码
- 'qrcode' also names, in rank order: `tool:qrcode`

## Guidance

QR codes, one for each string of texts (1 to 256: links, card ids, a label's lot numbers; at most 2,953 bytes each), drawn with python-qrcode (lincolnloop, BSD-3-Clause) to out/qr/0001.png ... (box px a module, default 10, and a quiet zone of border modules, default 4: keep 4 for print) and out/qr/0001.svg ... (one path each, for print and layout), numbered in the order of texts. error is the correction level: L 7 %, M 15 % (default), Q 25 %, H 30 % (use H when a logo or wear will cover part of it). version (1 to 40) fixes the size; left out, the smallest that fits. dark and light are [r, g, b] (default black on white), dark at least 100 luma levels darker. Each saved PNG is read back module by module before the call ends: out/qr.json gives, per code, version, modules, size_px and modules_wrong (0, or the call fails). Best for a scannable code on a card, a label, packaging or an end card. Not for a code that must look like art or carry a picture: draw over the SVG with image.edit and test it with a reader, or for barcodes such as EAN or Code 128: no operation draws those yet. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for QR codes for cards, labels and end cards. Not for linear barcodes: use web.capture.

## Choice

- Best for: QR codes for cards, labels and end cards
- Not for: linear barcodes
- Instead: `web.capture`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['image.qrcode'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.qrcode'] params and guidance
- Evidence (instead, row): ops.py OPS['web.capture'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Linked from

- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [qrcode](../tool/qrcode.md) (`tool:qrcode`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [python-qrcode README](https://github.com/lincolnloop/python-qrcode) · Reviewed 2026-12-14 · image.qrcode: pure Python QR code generator
  **Limit** · A logo corrupts modules; only error correction recovers them.
- [Custom eyes?](https://github.com/lincolnloop/python-qrcode/issues/237) · Reviewed 2026-12-14 · image.qrcode: styled module drawers can restyle the eyes
  **Limit** · A logo corrupts modules; only error correction recovers them.
