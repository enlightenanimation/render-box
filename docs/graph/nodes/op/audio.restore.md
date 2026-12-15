# audio.restore

Render Box operation · `op:audio.restore`

Restores a thin or noisy speech recording to full-band 48 kHz speech with LavaSR v2 (Apache-2.0 code and weights, 57 MB) on CPU: its denoiser cleans the voice, and its Vocos-based enhancer rebuilds the band the recording lost, up to 24...

- Source: ops.py (OPS['audio.restore'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.restore, bandwidth extension, phone audio to studio, speech restoration, upsample voice, 语音修复

## Guidance

Restores a thin or noisy speech recording to full-band 48 kHz speech with LavaSR v2 (Apache-2.0 code and weights, 57 MB) on CPU: its denoiser cleans the voice, and its Vocos-based enhancer rebuilds the band the recording lost, up to 24 kHz, while the band it kept stays the original's own. audio is any sound or video FFmpeg reads (its first audio stream, mixed to mono), up to 600 s. input_rate is the band the recording truly carries, not its file rate: 8000 for a phone call, 16000 (default) for most voice notes, archive interviews and TTS, 22050 or 24000 for a dull podcast. denoise (default true) runs the denoiser first; false keeps the room. Writes out/restored.wav (24-bit mono, 48 kHz, exactly the input's length, so it replaces the take on a timeline) and out/restore.json (the share of energy above input_rate/2 before and after, high_band_gain_db, and levels). A restore that adds under 3 dB of high band, or gives back silence, fails: the recording already carries that band, so lower input_rate or use audio.clean. Check the words with audio.transcribe on both files. Best for: a phone or Zoom interview, an archive voice or a thin TTS line cut beside studio speech. Not for: music or effects (speech only), steady room noise on a full-band take (audio.clean), or a voice change (audio.voice_convert). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for thin or phone-quality speech rebuilt to full band. Not for separating speech from music: use audio.isolate_voice.

## Choice

- Best for: thin or phone-quality speech rebuilt to full band
- Not for: separating speech from music
- Instead: `audio.isolate_voice`
- Costs: cpu on cpu, start 45.0 s, 0.1 s per input_second (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['audio.restore'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['audio.restore'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.isolate_voice'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.restore: writes out/restore.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row audio.restore: writes out/restored.wav
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row audio.restore: its guidance names ffmpeg
- uses [lavasr-denoiser](../tool/lavasr-denoiser.md) (`tool:lavasr-denoiser`): ops.py row audio.restore: its guidance names LavaSR
- uses [lavasr-v2-enhancer](../tool/lavasr-v2-enhancer.md) (`tool:lavasr-v2-enhancer`): ops.py row audio.restore: its guidance names LavaSR

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [lavasr-denoiser](../tool/lavasr-denoiser.md) (`tool:lavasr-denoiser`) uses this
- [lavasr-v2-enhancer](../tool/lavasr-v2-enhancer.md) (`tool:lavasr-v2-enhancer`) uses this
- [vocos](../tool/vocos.md) (`tool:vocos`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [LavaSR README](https://github.com/ysharma3501/LavaSR) · Reviewed 2026-12-14 · audio.restore: v2 speech enhancement and bandwidth extension, any input 8 to 48 kHz, speed and VRAM claims, VCTK log-spectral-distance comparison
  **Limit** · The authors' comparison is log-spectral distance on VCTK, not a listening test.
- [Not a Real-time model?](https://github.com/ysharma3501/LavaSR/issues/8) · Reviewed 2026-12-14 · audio.restore: the author confirms the released model is not causal
  **Limit** · The authors' comparison is log-spectral distance on VCTK, not a listening test.
- [The model doesn't quite work well it seems](https://github.com/ysharma3501/LavaSR/issues/17) · Reviewed 2026-12-14 · audio.restore: a user's odd cutoff on 32 kHz input; the author suspects it is out of domain
  **Limit** · The authors' comparison is log-spectral distance on VCTK, not a listening test.
