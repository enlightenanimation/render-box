# audio.direct

Render Box operation · `op:audio.direct`

Performs written lines to a direction word by word, with Qwen3-TTS 1.7B (Apache-2.0, audio.speak's engine), on a GPU machine when one is free and on CPU otherwise.

- Source: ops.py (OPS['audio.direct'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: audio.direct, direct a voice, prosody direction, 语音表演指导

## Guidance

Performs written lines to a direction word by word, with Qwen3-TTS 1.7B (Apache-2.0, audio.speak's engine), on a GPU machine when one is free and on CPU otherwise. script is a .json input: a studio.direction.v1, {fps, lines: [{id, speaker, text, voice or design, direction, curve, slot_s, seed}]}, 1 to 12 lines of up to 80 words, or a studio.timeline.v1 whose voice clips carry "line": {text, voice or design, direction, curve} (the clip's window is the slot). curve keys are {t: word index, pace_wps, pitch_st, energy_db, emphasis, pause_s}: pace (0.5 to 8 words a second), pitch (-6 to 6 semitones) and energy (-12 to 9 dB) run linearly between keys; emphasis (0 to 1) and pause_s (0 to 3 s of silence after the word) belong to their word. What is real: pauses (each phrase is generated on its own and the silence is exact), pace (each word is time-stretched to its planned length; the model has no speed control) and the direction in words. What is approximated: pitch, energy and emphasis are a pitch shift, a gain and a lengthening of the word after synthesis, with a word of instruction to the model. The line is scaled to slot_s by at most 0.8 to 1.25. Writes out/line_NN.wav (48 kHz mono 24-bit), out/plan.json (each word's planned onset and end, for audio.line_check and the timeline), out/report.json (the instruction and word bounds of each phrase, what was heard, the pitch moved) and out/metrics.json: each line heard back with whisper.cpp, its word error rate and onset error (blockers, as audio.line_check), its slot, and the pitch shift read back (a warning). Kokoro is not in the image. No real person's voice is copied. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [whisper.cpp](../tool/whisper-cpp.md) (`tool:whisper-cpp`): ops.py row audio.direct: its guidance names whisper.cpp

## Linked from

- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Qwen3-TTS](https://arxiv.org/pdf/2601.15621) · Reviewed 2026-12-12 · audio.direct uses the Qwen3-TTS CustomVoice or VoiceDesign model for directed lines. Compare the intended timing and prosody with the delivered words.
  **Limit** · The hosted route requires an eligible GPU worker. First-packet latency excludes alignment, readback and delivery of the full performance.
