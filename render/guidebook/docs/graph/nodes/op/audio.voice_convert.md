# audio.voice_convert

Render Box operation · `op:audio.voice_convert`

Converts the voice identity of one performance to a cleared reference voice with OpenVoice V2's tone colour converter, on CPU.

- Source: ops.py (OPS['audio.voice_convert'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.voice_convert, clone a voice, speech to speech, timbre transfer, voice clone, voice cloning, voice conversion, 声音克隆, 语音克隆, 音色转换
- 'voice clone' also names, in rank order: `project:elevenlabs`

## Guidance

Converts the voice identity of one performance to a cleared reference voice with OpenVoice V2's tone colour converter, on CPU. Use it only with the documented consent of the person whose voice is the target and of the performer; read the render-box-identity skill first. source is one voice with no music, a .wav of 0.75 to 300 s (at least 0.75 s of it speech) at a common rate (8, 11.025, 16, 22.05, 24, 32, 44.1, 48, 88.2 or 96 kHz); target is a .wav with at least 3 s of speech (10 s or more is better). Convert other audio with audio.process first, and cut a longer take at its pauses. The words, timing and delivery stay the source's; the timbre becomes the target's. Each output is separately editable: out/converted.wav (mono, 24-bit, at the source's rate and exactly its sample count, nothing time-stretched), out/source_se.json and out/target_se.json (the two speaker embeddings), out/timing.json (the take's lag against the source overall and for each stretch of speech, and its pauses matched to the source's) and out/report.json (pins, sha256s, levels and a weak same-model identity score). tau (0 to 1, default 0.3) is how much of the model's spread is sampled and seed (default 0) fixes the draw; torch always runs 16 threads, and on the machine where it was checked the same inputs, tau and seed gave the same take (other machines were not checked, so keep approved takes rather than regenerating them); to fix one line, convert only that take again. Limits: the model works at 22,050 Hz, so by design the take carries nothing above about 11 kHz (not measured); noisy, music-bed and multi-voice sources were not tested, expect poor results; no watermark is added; the measured take has had no listening test, so listen before you use one. consent is the render.consent.v1 .json record: project, document (where the signed permission is kept), disclosure, voice_owner (the person whose voice is taken on), performance_rights (the performer of the take) and non_deceptive, each exactly true, and inputs, the sha256 of source and target of this call. A call without it is refused before any machine; a record that grants less, or was made for other files, is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight is pulled or any model loads, and the report keeps the record's hash. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for an existing performance moved to a cleared voice. Not for speech from text: use audio.speak.

## Choice

- Best for: an existing performance moved to a cleared voice
- Not for: speech from text
- Instead: `audio.speak`
- Costs: cpu on cpu, start 45.0 s, 0.19 s per input_second (measured)
- Limits: A call without it is refused before any machine; a record that grants less, or was made for other files, is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight is pulled or any m; wall 900 s
- Model: OpenVoice V2
- Evidence (best_for, row): ops.py OPS['audio.voice_convert'] guidance
- Evidence (costs, farm): live 11-26 on 3XL (16 vCPU), the prototype module through sandbox.run: 0.19 s an input second for a 45 s 48 kHz source and a 48 s reference, cold, the model loa
- Evidence (limits, row): ops.py OPS['audio.voice_convert'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.speak'] guidance
- Empty for want of evidence: practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.voice_convert: writes out/source_se.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row audio.voice_convert: writes out/converted.wav
- uses [openvoice-lite](../tool/openvoice-lite.md) (`tool:openvoice-lite`): ops.py row audio.voice_convert: its guidance names OpenVoice
- uses [openvoice-v2-converter](../tool/openvoice-v2-converter.md) (`tool:openvoice-v2-converter`): ops.py row audio.voice_convert: its guidance names OpenVoice V2

## Linked from

- [render-box](../skill/render-box.md) (`skill:render-box`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenVoice](https://arxiv.org/pdf/2312.01479) · Reviewed 2026-12-12 · audio.voice_convert uses the OpenVoice V2 converter on a recorded performance and a reference WAV. Obtain documented consent for this use from the performer and reference speaker.
  **Limit** · The paper describes the earlier system. The call exports two speaker embeddings alongside the audio. Protect those files and review timing, pronunciation and artifacts.
