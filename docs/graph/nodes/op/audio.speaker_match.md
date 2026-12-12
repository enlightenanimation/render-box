# audio.speaker_match

Render Box operation · `op:audio.speaker_match`

Measures whether a recording (subject) sounds like the speaker of a reference: SpeechBrain's ECAPA-TDNN (Apache-2.0), on CPU.

- Source: ops.py (OPS['audio.speaker_match'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.speaker_match, speaker similarity, speaker verification, voice identity, 声纹匹配
- 'speaker similarity' also names, in rank order: `verifier:tts-wer-utmos-and-speaker-similarity-eval`, `verifier:likeness-stage-gates`

## Guidance

Measures whether a recording (subject) sounds like the speaker of a reference: SpeechBrain's ECAPA-TDNN (Apache-2.0), on CPU. Writes out/report.json: a cosine for the whole and for each 3 s of speech, and the worst. The same speaker is 0.25 and above by SpeechBrain's own figure; a match well above it on every window is a good take. Reads the first ten minutes. Music and noise lower it: clean the take first with audio.clean. Never proof of who a person is. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [speechbrain](../tool/speechbrain.md) (`tool:speechbrain`): ops.py row audio.speaker_match: its guidance names speechbrain

## Linked from

- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-studio-voice](../skill/render-studio-voice.md) (`skill:render-studio-voice`) uses this
