# audio.transcribe

Render Box operation · `op:audio.transcribe`

Speech to text with whisper.cpp (the small multilingual model) from any audio or video input: out/transcript.json (language, text, and every word with its start, end and probability), and captions as out/transcript.srt, .vtt and .ass.

- Source: ops.py (OPS['audio.transcribe'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.transcribe, automatic transcription, speech to text, 语音转文字

## Guidance

Speech to text with whisper.cpp (the small multilingual model) from any audio or video input: out/transcript.json (language, text, and every word with its start, end and probability), and captions as out/transcript.srt, .vtt and .ass. language is a code like en (default auto-detect). Over audio with no speech it still writes text such as [MUSIC] or (audience applauding), so a non-blank line is not proof of speech. For many files, open a session of this op (op_family audio.transcribe): it loads the model once, each session call names its own audio and language, and the words and captions are the same as a one-shot call's; close it when done, since a session bills each second it is held. The loaded scene, or the loaded models, stay warm on their machine after a call: the next call of the same scene or models from the same workspace starts there, skipping the load, and a call's items (a long frame range is split into items) go through it one after another, so each machine the call uses loads it once. It stays warm 60 seconds after a call; where the call's limits take keep_warm_s it sets that time, 0 to 900, 0 for none (each call then loads it again), and the latest any call asked for wins. A warm one is released first when every machine is taken and a job waits for one. The result's warm field says what was loaded, reused and kept until when. With keep_warm_s 0, nothing is kept warm and a call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: world source. Save only editable source selected for reuse. Merge text by unit or line. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for speech to timed words and captions. Not for words you already know: use audio.align.

## Choice

- Best for: speech to timed words and captions
- Not for: words you already know
- Instead: `audio.align`
- Costs: cpu on cpu, start 45.0 s, 1.5 s per input_second (measured)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 3600 s
- Model: whisper.cpp small
- Evidence (best_for, row): ops.py OPS['audio.transcribe'] guidance
- Evidence (costs, farm): live 11-17 on 3XL, whisper.cpp small, slower than real time: 1.4 to 1.6 s an input second over four calls of 34 to 91 s of audio (jobs 24bbb062, 47e2897f, 9fafb
- Evidence (limits, row): ops.py OPS['audio.transcribe'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.align'] guidance
- Empty for want of evidence: practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.transcribe: writes out/transcript.json
- uses [SubRip subtitles (.srt)](../format/srt.md) (`format:srt`): ops.py row audio.transcribe: writes out/transcript.srt
- uses [whisper.cpp](../tool/whisper-cpp.md) (`tool:whisper-cpp`): ops.py row audio.transcribe: its guidance names whisper.cpp

## Linked from

- [Transcribe a song to word-timed LRC](../method/transcribe-a-song-to-word-timed-lrc.md) (`method:transcribe-a-song-to-word-timed-lrc`) alternative to this
- [Nemotron ASR Streaming 0.6B](../model/nvidia--nemotron-asr-streaming-0.6b.md) (`model:nvidia/nemotron-asr-streaming-0.6b`) alternative to this
- [render-box-app-and-website-demo](../skill/render-box-app-and-website-demo.md) (`skill:render-box-app-and-website-demo`) uses this
- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-character-sheet-from-references](../skill/render-box-character-sheet-from-references.md) (`skill:render-box-character-sheet-from-references`) uses this
- [render-box-data-and-documentary-story](../skill/render-box-data-and-documentary-story.md) (`skill:render-box-data-and-documentary-story`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-speech-recognition-detail](../skill/render-box-speech-recognition-detail.md) (`skill:render-box-speech-recognition-detail`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
- [render-studio-script](../skill/render-studio-script.md) (`skill:render-studio-script`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [render-studio-voice](../skill/render-studio-voice.md) (`skill:render-studio-voice`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Big captions](../style/kinetic-typography--big-captions.md) (`style:kinetic-typography/big-captions`) uses this
- [Lyric typography edit](../style/kinetic-typography--lyric-typography-edit.md) (`style:kinetic-typography/lyric-typography-edit`) uses this
- [Speech typography](../style/kinetic-typography--speech-typography.md) (`style:kinetic-typography/speech-typography`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Whisper paper](https://arxiv.org/abs/2212.04356) · Reviewed 2026-12-12 · For audio.transcribe, compare normalized transcripts with licensed human references by language and recording conditions.
  **Limit** · Recognition accuracy can flag changes in words after conversion. Speaker similarity still needs independent listening tests.
- [whisper.cpp implementation](https://github.com/ggml-org/whisper.cpp) · Reviewed 2026-12-12 · audio.transcribe uses whisper.cpp. The worker defaults to multilingual small and accepts audio and an optional language. Record the exact worker and model file when comparing timings.
  **Limit** · The operation exposes no model or quantization selector. Verify word timings against manual alignments and measure this build separately.
