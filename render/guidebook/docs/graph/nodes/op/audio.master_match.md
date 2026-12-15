# audio.master_match

Render Box operation · `op:audio.master_match`

Masters a finished mix to match a reference track with Matchering 2.0.6 (Sergree, GPL-3.0, run as its own program in its own Python): it matches the reference's loudness (RMS), frequency response, peak level and stereo width, and limits...

- Source: ops.py (OPS['audio.master_match'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.master_match, match a reference track, reference mastering, 参考母带处理
- 'reference mastering' also names, in rank order: `repo:sergree/matchering`

## Guidance

Masters a finished mix to match a reference track with Matchering 2.0.6 (Sergree, GPL-3.0, run as its own program in its own Python): it matches the reference's loudness (RMS), frequency response, peak level and stereo width, and limits the peaks with its own limiter. audio is the mix and reference a released track in the sound you want; any audio or video file, each decoded to 44.1 kHz stereo first, at least a few seconds, at most about 15 minutes. Writes out/mastered.wav (24-bit) and out/master.json: lufs (target, reference, result; EBU R128 integrated), loudness_gap_lu and spectrum_gap_db (mean distance of the third-octave spectrum, each normalised to its own level) of the target and of the result from the reference, and moved_toward_reference. A reference much louder or brighter than the mix can pump or hiss: compare the result with the mix before using it. Best for a music video's track or an ad's mix that must sit beside a released song. Not for speech levelling: use audio.loudness; not for a mix that has no reference: use audio.loudness to a target. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for mastering a finished mix to a reference track. Not for cleaning a noisy dialogue take: use audio.clean.

## Choice

- Best for: mastering a finished mix to a reference track
- Not for: cleaning a noisy dialogue take
- Instead: `audio.clean`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per input_second (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['audio.master_match'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['audio.master_match'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.clean'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.master_match: writes out/master.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row audio.master_match: writes out/mastered.wav
- uses [matchering](../tool/matchering.md) (`tool:matchering`): ops.py row audio.master_match: its guidance names matchering

## Linked from

- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [matchering](../tool/matchering.md) (`tool:matchering`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Matchering 2.0 README](https://github.com/sergree/matchering) · Reviewed 2026-12-14 · audio.master_match: matches RMS, frequency response, peak and stereo width to a reference; GPL-3.0; quotes a third-party review ranking it 3rd of 12 with a carefully chosen reference
  **Limit** · Each file at least a few seconds and at most about 15 minutes, decoded to 44.1 kHz stereo.
- [Reduce the intensity of the limiter](https://github.com/sergree/matchering/issues/65) · Reviewed 2026-12-14 · audio.master_match: users report limiting too strong on some results and heavy on bass; no intensity slider
  **Limit** · Each file at least a few seconds and at most about 15 minutes, decoded to 44.1 kHz stereo.
- [Improve our brickwall limiter](https://github.com/sergree/matchering/issues/15) · Reviewed 2026-12-14 · audio.master_match: the author says the limiter is the bottleneck, seen with very loud references
  **Limit** · Each file at least a few seconds and at most about 15 minutes, decoded to 44.1 kHz stereo.
