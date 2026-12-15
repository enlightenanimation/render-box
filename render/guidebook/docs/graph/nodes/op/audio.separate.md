# audio.separate

Render Box operation · `op:audio.separate`

Splits a song or a mix into its stems with Demucs' htdemucs model (MIT, 0.08 GB) on CPU.

- Source: ops.py (OPS['audio.separate'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.separate, 音轨分离

## Guidance

Splits a song or a mix into its stems with Demucs' htdemucs model (MIT, 0.08 GB) on CPU. audio is any sound or video FFmpeg reads, up to 600 s; it is decoded to 44.1 kHz stereo. stems four (default) writes out/stems/drums.wav, bass.wav, other.wav and vocals.wav; stems vocals writes vocals.wav and instrumental.wav, the other three summed. Each is a 24-bit stereo WAV as long as the input. out/separate.json gives each stem's peak and level and sum_error_db, how far the stems are from adding back up to the input: under -30 they do. The same input gives the same stems. The model was trained on music: on a film mix it keeps voices in vocals and puts effects and ambience in other, so check each stem by ear and with audio.measure. Resample with audio.process before a mix at 48 kHz. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for splitting a song into drums, bass, vocals, other. Not for speech noise removal: use audio.clean.

## Choice

- Best for: splitting a song into drums, bass, vocals, other
- Not for: speech noise removal
- Instead: `audio.clean`
- Costs: cpu on cpu, start 45.0 s, 1.5 s per input_second (estimate)
- Limits: audio is any sound or video FFmpeg reads, up to 600 s; json gives each stem's peak and level and sum_error_db, how far the stems are from adding back up to the input; each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 3600 s
- Model: Demucs htdemucs
- Evidence (best_for, row): ops.py OPS['audio.separate'] guidance
- Evidence (costs, estimate): an untimed estimate for htdemucs on 16 CPU cores, until an image is baked with it
- Evidence (limits, row): ops.py OPS['audio.separate'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.clean'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row audio.separate: its guidance names ffmpeg

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-character-sheet-from-references](../skill/render-box-character-sheet-from-references.md) (`skill:render-box-character-sheet-from-references`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Demucs (htdemucs)](https://github.com/facebookresearch/demucs) · Reviewed 2026-12-13 · audio.separate splits a song or a mix into drums, bass, other and vocals with Demucs' htdemucs model on CPU.
  **Limit** · The model was trained on music: on a film mix effects and ambience land in other, so each stem is checked by ear and with audio.measure. Untimed until an image is built with it.
