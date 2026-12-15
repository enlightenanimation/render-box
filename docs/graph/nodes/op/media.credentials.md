# media.credentials

Render Box operation · `op:media.credentials`

Signs Content Credentials (a C2PA manifest, through c2pa-python) into a finished file, or reads them back.

- Source: ops.py (OPS['media.credentials'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: C2PA signing, Content Credentials, media.credentials, 内容凭证签名

## Guidance

Signs Content Credentials (a C2PA manifest, through c2pa-python) into a finished file, or reads them back. file is a .png, .jpg, .webp, .tif, .gif, .avif, .svg, .mp4, .mov, .m4a, .wav, .mp3, .flac or .pdf of at most 2 GB. mode sign (the default) needs cert, a PEM file holding the signer's certificate first and the CA certificates above it (C2PA refuses a self-signed signer), and key, its unencrypted PEM private key; alg (default es256) must match the key. The manifest names Render Box as the generator, the certificate's subject as the signer, title (up to 64 letters, digits, - or _; default the file name), and how the file was made as an IPTC digital source type: source_type algorithmicMedia (the default: drawn by code), trainedAlgorithmicMedia (a generative model made it), compositeWithTrainedAlgorithmicMedia, compositeSynthetic, composite or digitalCapture. A file that already carries credentials keeps them as the parent of the new manifest (c2pa.opened, then c2pa.edited). Writes out/signed<same suffix> and out/credentials.json: the state, intact (no code that breaks the hash or the signature), the failure codes, the signer, the generator, the source type and both files' SHA-256. The signed file is read back before it is kept: one that does not read back whole fails. mode read writes only out/credentials.json (present false for a file without credentials). Any later byte change, a re-encode, a resize or a crop breaks the hash and reads back as not intact, so sign last, after the final transcode. The call has no network: no time stamp is added, and trust is not judged here; a reader whose trust list lacks your certificate's root shows signingCredential.untrusted while the file is intact. The key reaches the call as an input and is neither kept nor written out. Best for labelling delivered stills, clips and audio with who made them and how. Not for marks that must survive a re-encode or a screenshot: use an invisible watermark. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. Best for signing or reading Content Credentials in a delivered file. Not for a mark that survives re-encoding: use image.watermark.

## Choice

- Best for: signing or reading Content Credentials in a delivered file
- Not for: a mark that survives re-encoding
- Instead: `image.watermark`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['media.credentials'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['media.credentials'] params and guidance
- Evidence (instead, row): ops.py OPS['image.watermark'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [c2pa-python](../tool/c2pa-python.md) (`tool:c2pa-python`): ops.py row media.credentials: its guidance names c2pa-python

## Linked from

- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [c2pa-python README](https://github.com/contentauth/c2pa-python) · Reviewed 2026-12-14 · media.credentials: create, sign, validate and read C2PA manifests
  **Limit** · C2PA data is file metadata that can be removed easily.
- [asset could not be parsed: Bad BMFF](https://github.com/contentauth/c2pa-python/issues/114) · Reviewed 2026-12-14 · media.credentials: MOV signing failed via a stream and worked by file path
  **Limit** · C2PA data is file metadata that can be removed easily.
