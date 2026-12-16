# audio.align

Render Box operation · `op:audio.align`

Places words you already know (a lyric, a script) on the sound, so captions and lyric videos show your spelling and not a recogniser's guess: audio is the voice (any audio or video file, at most 600 s), text a .txt file with one...

- Source: ops.py (OPS['audio.align'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.align, 歌词时间对齐

## Guidance

Places words you already know (a lyric, a script) on the sound, so captions and lyric videos show your spelling and not a recogniser's guess: audio is the voice (any audio or video file, at most 600 s), text a .txt file with one displayed line a line. wav2vec2-base-960h (Apache-2.0, 0.38 GB), on CPU, hears which letter each 20 ms sounds like, and our own code finds the one path that spells the text in order. English only (language en, the default): spell numbers and signs out, a word with no letter is refused. Writes out/alignment.json, {lines: [{text, start_s, end_s, words: [{text, start_s, end_s, score}]}]}, and out/captions.srt, a caption a line. score is the mean probability of a word's letters; when more than a tenth of the words score under 0.2 the call fails and says so, because the text does not match the sound or the voice is buried: for a song, align the separated vocal, not the full mix. Sung vocals are unmeasured. When the words are not known, use audio.transcribe instead. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for placing known words (script, lyric) on a voice. Not for unknown speech: use audio.transcribe.

## Choice

- Best for: placing known words (script, lyric) on a voice
- Not for: unknown speech
- Instead: `audio.transcribe`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per input_second (estimate)
- Limits: audio is the voice (any audio or video file, at most 600 s), text a; spell numbers and signs out, a word with no letter is refused; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['audio.align'] guidance
- Evidence (costs, estimate): design estimate, not a live call: the model was never run here; untimed until an image build
- Evidence (limits, row): ops.py OPS['audio.align'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.transcribe'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.align: writes out/alignment.json
- uses [SubRip subtitles (.srt)](../format/srt.md) (`format:srt`): ops.py row audio.align: writes out/captions.srt
- uses [wav2vec2-base-960h](../tool/wav2vec2-base-960h.md) (`tool:wav2vec2-base-960h`): ops.py row audio.align: its guidance names wav2vec2-base-960h

## Linked from

- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-character-sheet-from-references](../skill/render-box-character-sheet-from-references.md) (`skill:render-box-character-sheet-from-references`) uses this
- [render-box-hosted-voice-music-and-effects](../skill/render-box-hosted-voice-music-and-effects.md) (`skill:render-box-hosted-voice-music-and-effects`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-natural-talking-head](../skill/render-box-natural-talking-head.md) (`skill:render-box-natural-talking-head`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [render-studio-voice](../skill/render-studio-voice.md) (`skill:render-studio-voice`) uses this
- [wav2vec2-base-960h](../tool/wav2vec2-base-960h.md) (`tool:wav2vec2-base-960h`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [wav2vec2-base-960h model card](https://huggingface.co/facebook/wav2vec2-base-960h) · Reviewed 2026-12-13 · audio.align places words you supply on the sound with wav2vec2-base-960h's letter scores and our own alignment, on CPU.
  **Limit** · The model was trained on read English speech at 16 kHz: it is English only, and sung or noisy voices align less surely. Untimed until an image is built with it.
