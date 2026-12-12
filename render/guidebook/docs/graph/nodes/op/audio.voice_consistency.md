# audio.voice_consistency

Render Box operation · `op:audio.voice_consistency`

Scores whether each character sounds the same across lines: SpeechBrain's ECAPA-TDNN (Apache-2.0, 83 MB), on CPU.

- Source: ops.py (OPS['audio.voice_consistency'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.voice_consistency, speaker continuity, voice consistency, voice drift, 声线一致性

## Guidance

Scores whether each character sounds the same across lines: SpeechBrain's ECAPA-TDNN (Apache-2.0, 83 MB), on CPU. takes lists 2 to 32 of the call's inputs (any audio or video, the first ten minutes of each), and speakers the character of each, in the same order. Each take is compared with the mean of its character's other takes. Blocker: same_character, every take at least min_cosine (default 0.25, SpeechBrain's own same-speaker figure). Warnings: consistent, every take at least 0.5; distinct_characters, no two characters' means at 0.5 or above. Writes out/metrics.json with each take's cosine and each character's worst. A designed voice drifts a little from line to line: bring a low take to its character with audio.voice_convert. A measure, never proof of who speaks. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.voice_consistency: writes out/metrics.json
- uses [speechbrain](../tool/speechbrain.md) (`tool:speechbrain`): ops.py row audio.voice_consistency: its guidance names speechbrain

## Linked from

- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ECAPA-TDNN](https://arxiv.org/pdf/2005.07143) · Reviewed 2026-12-12 · audio.voice_consistency — Compare speaker embeddings across the lines for each character. Review outliers alongside the actual lines.
  **Limit** · A stable embedding can miss distortion, expression drift or incorrect words. Do not infer identity from this measure.
- [SpeechBrain ECAPA-TDNN VoxCeleb model card at the worker revision](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/blob/0f99f2d0ebe89ac095bcc5903c4dd8f72b367286/README.md) · Reviewed 2026-12-12 · audio.voice_consistency uses these embeddings and compares each take to the mean of the other takes for its character. Keep takes and speakers in the same order.
  **Limit** · The worker defines this grouping and the min_cosine check. A character with a single take has no within-character comparison. Check coverage before interpreting the report.
