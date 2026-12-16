# audio.watermark

Render Box operation · `op:audio.watermark`

Puts an inaudible AudioSeal watermark in speech, or reads one (Meta, MIT code and weights; the 16-bit generator and detector, 0.09 GB pulled on demand), on CPU, so a voice track you made can later be recognised after it is re-encoded.

- Source: ops.py (OPS['audio.watermark'])
- Status: waiting for a proven image
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: AI voice mark, audio watermark, audio.watermark, speech watermark, 音频水印

## Guidance

Puts an inaudible AudioSeal watermark in speech, or reads one (Meta, MIT code and weights; the 16-bit generator and detector, 0.09 GB pulled on demand), on CPU, so a voice track you made can later be recognised after it is re-encoded. audio is any sound or video FFmpeg reads, 1 to 600 s. mode mark (default) needs message, a whole number 0 to 65535 (16 bits: a release or a project code that points at a record you keep), and takes strength (0.25 to 2.0, default 1.0, the publisher's level). The model works at 16 kHz: the watermark it makes is resampled and added to the sound at 48 kHz on every channel (mono or stereo, as the input), so the voice itself never passes through a model. Writes out/marked.wav (24-bit, 48 kHz) and out/watermark.json: message, bits, snr_db (the mark's level under the sound) and read_back, the mark read from the written file as it is and after an MP3 re-encode at 64 kbit/s, with survives listing those whose message matched. A mark that does not read back from the written file fails the call. mode read writes only out/watermark.json: found (the detector finds at least half the frames marked), marked_share and message; found false means not read, never proof that the sound was not marked. Best for marking generated or cloned speech (audio.speak, audio.voice_clone) before it leaves, and checking a clip that came back from a platform. Not for music under the voice: it was trained on speech, so mark the voice stem before the mix; not for signed provenance, which needs a content credential. The weights are not in the image: a machine pulls them the first time, and a service that has not mirrored them answers WEIGHTS_NOT_MIRRORED:audioseal-16bits. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for an inaudible mark in speech that survives re-encoding. Not for signed provenance a viewer can check: use media.credentials.

## Choice

- Best for: an inaudible mark in speech that survives re-encoding
- Not for: signed provenance a viewer can check
- Instead: `media.credentials`
- Costs: cpu on cpu, start 45.0 s, 0.2 s per input_second (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['audio.watermark'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['audio.watermark'] params and guidance
- Evidence (instead, row): ops.py OPS['media.credentials'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [audioseal](../tool/audioseal.md) (`tool:audioseal`): ops.py row audio.watermark: its guidance names audioseal
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row audio.watermark: its guidance names ffmpeg

## Linked from

- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [audioseal](../tool/audioseal.md) (`tool:audioseal`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [AudioSeal README](https://github.com/facebookresearch/audioseal) · Reviewed 2026-12-14 · audio.watermark: localized watermarking and fast detector for speech; MIT code and weights; ICML 2024
  **Limit** · The model works at 16 kHz; the mark is resampled and added at 48 kHz.
- [Started testing this. False positives abound](https://github.com/facebookresearch/audioseal/issues/14) · Reviewed 2026-12-14 · audio.watermark: a user's false positives on all samples and the authors' attempt to reproduce
  **Limit** · The model works at 16 kHz; the mark is resampled and added at 48 kHz.
- [Watermark contained only in the 100 first samples](https://github.com/facebookresearch/audioseal/issues/52) · Reviewed 2026-12-14 · audio.watermark: detection is robust to cropping but message decoding depends on the start of the audio
  **Limit** · The model works at 16 kHz; the mark is resampled and added at 48 kHz.
