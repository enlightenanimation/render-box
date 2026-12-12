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

Takes steady noise, hum and room tone out of a speech recording and gives back a take with the same length, sample rate and channel count, with the same number of samples, so it lines up with the original: out/cleaned.wav has the input's sample rate, channel count and number of samples (each method's delay is measured against the input and removed), so it replaces the original on a timeline without drifting; out/report.json holds the delay removed, loudness and peak before and after, and clipping. Any audio or video input; its first audio stream is read. method deepfilternet3 (default) is DeepFilterNet 3, a neural speech enhancer (amd64 engines only; elsewhere use ffmpeg_afftdn): atten_limit_db caps the reduction (100, the default, is none) and postfilter is stronger on faint noise but can thin the voice. ffmpeg_afftdn is FFmpeg's FFT denoiser (reduction_db, default 12) after a highpass_hz rumble filter (default 70, 0 for none). bit_depth 16 (default), 24 or 32 (float). Keep the original take: the cleaned one is a separate file, and a correction cleans only that take again. One call takes up to ten minutes of stereo (twenty of mono) at 48 kHz; cut a longer take at its pauses. Measured on one 40 s take with synthetic pink noise, hum and clicks 8 dB under the speech: deepfilternet3 raised the waveform SNR from 11.9 to 17.5 dB and took the hum down by about 23 dB; ffmpeg_afftdn lowered the waveform SNR (its high-pass shifts phase) and on a phase-blind measure gained under 1 dB (FFmpeg 8.0.1, not the image's 9.0.2). For a take longer than 200 s set wallS (limits.wall_s on the engine's own API) to about 0.6 times its length in seconds. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.clean: writes out/report.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row audio.clean: writes out/cleaned.wav
- uses [deep-filter](../tool/deep-filter.md) (`tool:deep-filter`): ops.py row audio.clean: its guidance names DeepFilterNet
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row audio.clean: its guidance names ffmpeg
- uses [tone](../tool/tone.md) (`tool:tone`): ops.py row audio.clean: its guidance names tone

## Linked from

- [render-box](../skill/render-box.md) (`skill:render-box`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-speech-recognition-detail](../skill/render-box-speech-recognition-detail.md) (`skill:render-box-speech-recognition-detail`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
