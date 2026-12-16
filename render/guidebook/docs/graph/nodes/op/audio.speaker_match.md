# audio.speaker_match

Render Box operation · `op:audio.speaker_match`

Measures whether a recording (subject) sounds like the speaker of a reference: SpeechBrain's ECAPA-TDNN (Apache-2.0), on CPU.

- Source: ops.py (OPS['audio.speaker_match'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.speaker_match, speaker similarity, speaker verification, voice identity, 声纹匹配
- 'speaker similarity' also names, in rank order: `verifier:likeness-stage-gates`, `verifier:tts-wer-utmos-and-speaker-similarity-eval`

## Guidance

Measures whether a recording (subject) sounds like the speaker of a reference: SpeechBrain's ECAPA-TDNN (Apache-2.0), on CPU. Writes out/report.json: a cosine for the whole and for each 3 s of speech, and the worst. The same speaker is 0.25 and above by SpeechBrain's own figure; a match well above it on every window is a good take. Reads the first ten minutes. Music and noise lower it: clean the take first with audio.clean. Never proof of who a person is. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for whether a take sounds like a reference speaker. Not for many characters across lines: use audio.voice_consistency.

## Choice

- Best for: whether a take sounds like a reference speaker
- Not for: many characters across lines
- Instead: `audio.voice_consistency`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per input_second (measured)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Model: ECAPA-TDNN
- Evidence (best_for, row): ops.py OPS['audio.speaker_match'] guidance
- Evidence (costs, farm): live 12-01 on 3XL's 16 vCPU: 3.4 s of speech in 16 s on a machine just made, nearly all of it the model's first read
- Evidence (limits, row): ops.py OPS['audio.speaker_match'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.voice_consistency'] guidance
- Empty for want of evidence: practitioner_link

## Links

- uses [speechbrain](../tool/speechbrain.md) (`tool:speechbrain`): ops.py row audio.speaker_match: its guidance names speechbrain

## Linked from

- [render-box-character-sheet-from-references](../skill/render-box-character-sheet-from-references.md) (`skill:render-box-character-sheet-from-references`) uses this
- [render-box-hosted-voice-music-and-effects](../skill/render-box-hosted-voice-music-and-effects.md) (`skill:render-box-hosted-voice-music-and-effects`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-natural-talking-head](../skill/render-box-natural-talking-head.md) (`skill:render-box-natural-talking-head`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-studio-voice](../skill/render-studio-voice.md) (`skill:render-studio-voice`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ECAPA-TDNN](https://arxiv.org/pdf/2005.07143) · Reviewed 2026-12-12 · audio.speaker_match — Compare two authorized recordings with speaker embeddings. Include variation in text, microphone and acoustic conditions in the evaluation.
  **Limit** · Benchmark error changes across VoxCeleb splits. A continuity score cannot establish identity, ownership, consent or synthesis quality.
- [SpeechBrain ECAPA-TDNN VoxCeleb model card at the worker revision](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/blob/0f99f2d0ebe89ac095bcc5903c4dd8f72b367286/README.md) · Reviewed 2026-12-12 · audio.speaker_match encodes 16 kHz mono reference and subject audio with this model. Compare whole_cosine with the reported window scores to locate possible changes within a take.
  **Limit** · The worker skips windows that are too short or quiet. A missing window carries no evidence of continuity. Review the source recording and use only authorized material.
