# audio.clean

Render Box operation · `op:audio.clean`

Takes steady noise, hum and room tone out of a speech recording and gives back a take with the same length, sample rate and channel count, with the same number of samples, so it lines up with the original: out/cleaned.wav has the...

- Source: ops.py (OPS['audio.clean'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.clean, denoise speech, remove hiss, 语音降噪

## Guidance

Takes steady noise, hum and room tone out of a speech recording and gives back a take with the same length, sample rate and channel count, with the same number of samples, so it lines up with the original: out/cleaned.wav has the input's sample rate, channel count and number of samples (each method's delay is measured against the input and removed), so it replaces the original on a timeline without drifting; out/report.json holds the delay removed, loudness and peak before and after, and clipping. Any audio or video input; its first audio stream is read. method deepfilternet3 (default) is DeepFilterNet 3, a neural speech enhancer (amd64 engines only; elsewhere use ffmpeg_afftdn): atten_limit_db caps the reduction (100, the default, is none) and postfilter is stronger on faint noise but can thin the voice. ffmpeg_afftdn is FFmpeg's FFT denoiser (reduction_db, default 12) after a highpass_hz rumble filter (default 70, 0 for none). method wpe takes the room's late reverberation (echo, not noise) out of the take with weighted prediction error (nara_wpe 0.0.11 by Paderborn University, MIT, in NumPy, no model) over a 32 ms Hann STFT, each channel on its own: wpe_taps (default 10) frames of prediction, after wpe_delay (default 3) frames kept as the direct sound, wpe_iterations (default 3); a long room wants wpe_taps 20 to 30. Measured on a seeded synthetic room (RT60 0.6 s, 16 kHz, 6.5 s of speech-like syllables): the late reverberation fell by 0.9 dB with the defaults and 1.8 dB with wpe_taps 30, and the SI-SDR against the direct and early sound rose from 6.0 to 7.6 dB: one channel takes a little of the room away, not all of it. Clean the reverberation first, then the noise with a second call. Best for a take recorded in an echoing room. Not for steady noise or hum: use method deepfilternet3 or ffmpeg_afftdn. bit_depth 16 (default), 24 or 32 (float). Keep the original take: the cleaned one is a separate file, and a correction cleans only that take again. One call takes up to ten minutes of stereo (twenty of mono) at 48 kHz; cut a longer take at its pauses. Measured on one 40 s take with synthetic pink noise, hum and clicks 8 dB under the speech: deepfilternet3 raised the waveform SNR from 11.9 to 17.5 dB and took the hum down by about 23 dB; ffmpeg_afftdn lowered the waveform SNR (its high-pass shifts phase) and on a phase-blind measure gained under 1 dB (FFmpeg 8.0.1, not the image's 9.0.2). For a take longer than 200 s set wallS (limits.wall_s on the engine's own API) to about 0.6 times its length in seconds. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for steady noise and hum out of speech, length kept. Not for a song's stems: use audio.separate.

## Choice

- Best for: steady noise and hum out of speech, length kept
- Not for: a song's stems
- Instead: `audio.separate`
- Costs: cpu on cpu, start 45.0 s, 0.185 s per input_second (measured)
- Limits: One call takes up to ten minutes of stereo (twenty of mono) at 48 kHz; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['audio.clean'] guidance
- Evidence (costs, farm): live 11-26 on 3XL (16 vCPU), a machine other jobs shared, the prototype module through sandbox.run: deepfilternet3 0.185 s an input second on a 40 s 48 kHz mono
- Evidence (limits, row): ops.py OPS['audio.clean'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.separate'] guidance
- Empty for want of evidence: model, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.clean: writes out/report.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row audio.clean: writes out/cleaned.wav
- uses [deep-filter](../tool/deep-filter.md) (`tool:deep-filter`): ops.py row audio.clean: its guidance names DeepFilterNet
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row audio.clean: its guidance names ffmpeg
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row audio.clean: its guidance names numpy

## Linked from

- [nara_wpe](../repo/fgnt--nara_wpe.md) (`repo:fgnt/nara_wpe`) uses this
- [Inworld Voice Isolator](../repo/inworld-ai--voice-isolator.md) (`repo:inworld-ai/voice-isolator`) uses this
- [ClearerVoice-Studio (ClearVoice)](../repo/modelscope--clearervoice-studio.md) (`repo:modelscope/clearervoice-studio`) uses this
- [Resemble Enhance](../repo/resemble-ai--resemble-enhance.md) (`repo:resemble-ai/resemble-enhance`) uses this
- [noisereduce](../repo/timsainb--noisereduce.md) (`repo:timsainb/noisereduce`) uses this
- [LavaSR](../repo/ysharma3501--lavasr.md) (`repo:ysharma3501/lavasr`) uses this
- [render-box](../skill/render-box.md) (`skill:render-box`) uses this
- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-character-sheet-from-references](../skill/render-box-character-sheet-from-references.md) (`skill:render-box-character-sheet-from-references`) uses this
- [render-box-data-and-documentary-story](../skill/render-box-data-and-documentary-story.md) (`skill:render-box-data-and-documentary-story`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-hosted-voice-music-and-effects](../skill/render-box-hosted-voice-music-and-effects.md) (`skill:render-box-hosted-voice-music-and-effects`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-speech-recognition-detail](../skill/render-box-speech-recognition-detail.md) (`skill:render-box-speech-recognition-detail`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Schröter et al. on DeepFilterNet3 speech enhancement](https://arxiv.org/abs/2305.08227) · Reviewed 2026-12-12 · audio.clean defaults to deepfilternet3 on supported engines. The paper describes frequency-domain filtering across successive frames. Compare consonant detail and residual noise with and without postfilter.
  **Limit** · The paper evaluates a single-channel method. The Render Box wrapper handles channels, resampling and delay compensation. Check sample alignment and clipping on the returned file.
- [FFmpeg afftdn noise reduction](https://ffmpeg.org/ffmpeg-filters.html#afftdn) · Reviewed 2026-12-12 · audio.clean also offers method ffmpeg_afftdn. The worker applies an optional high-pass filter before FFT denoising and maps reduction_db to the filter’s noise reduction control.
  **Limit** · The operation limits reduction_db to 6–40 dB and selects its own noise tracking settings. Keep the input and compare intelligibility against the neural method.
- [Scale-invariant signal-to-distortion ratio paper](https://arxiv.org/abs/1811.02508) · Reviewed 2026-12-12 · For audio.clean, use a clean, time-aligned reference to calculate SI-SDR separately for the noisy input and cleaned signal, then report the change.
  **Limit** · Define a silence policy before scoring. Check absolute level, intelligibility and sample count separately because SI-SDR can miss gain changes.
