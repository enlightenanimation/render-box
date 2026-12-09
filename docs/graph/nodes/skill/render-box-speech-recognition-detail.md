# render-box-speech-recognition-detail

Render Box skill · `skill:render-box-speech-recognition-detail`

Go deeper than render-box-speech on Render Box with sandbox.run - find where speech starts and stops (Silero VAD), get a second transcript from Parakeet through onnx-asr, and compare how close two recordings are as voices (SpeechBrain ECAPA embeddings). Load it when a person needs speech cuts by voice activity, a non-whisper transcript, or a speaker-closeness number, after render-box-speech.

- Source: skills/render-box-speech-recognition-detail/SKILL.md

## Links

- uses [audio.clean](../op/audio.clean.md) (`op:audio.clean`): skills/render-box-speech-recognition-detail/SKILL.md:70 names audio.clean
- uses [audio.process](../op/audio.process.md) (`op:audio.process`): skills/render-box-speech-recognition-detail/SKILL.md:34 names audio.process
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-box-speech-recognition-detail/SKILL.md:8 names audio.transcribe
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-speech-recognition-detail/SKILL.md:3 names sandbox.run
- uses [ggml-small.bin](../tool/ggml-small-bin.md) (`tool:ggml-small-bin`): skills/render-box-speech-recognition-detail/SKILL.md:22 names ggml-small
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-speech-recognition-detail/SKILL.md:26 names numpy
- uses [onnx-asr](../tool/onnx-asr.md) (`tool:onnx-asr`): skills/render-box-speech-recognition-detail/SKILL.md:3 names onnx-asr
- uses [parakeet-tdt-0.6b-v3-int8](../tool/parakeet-tdt-0-6b-v3-int8.md) (`tool:parakeet-tdt-0-6b-v3-int8`): skills/render-box-speech-recognition-detail/SKILL.md:23 names parakeet-tdt-0.6b-v3-int8
- uses [silero-vad](../tool/silero-vad.md) (`tool:silero-vad`): skills/render-box-speech-recognition-detail/SKILL.md:24 names silero-vad
- uses [soundfile](../tool/soundfile.md) (`tool:soundfile`): skills/render-box-speech-recognition-detail/SKILL.md:26 names soundfile
- uses [speechbrain](../tool/speechbrain.md) (`tool:speechbrain`): skills/render-box-speech-recognition-detail/SKILL.md:3 names speechbrain
- uses [spkrec-ecapa-voxceleb](../tool/spkrec-ecapa-voxceleb.md) (`tool:spkrec-ecapa-voxceleb`): skills/render-box-speech-recognition-detail/SKILL.md:15 names spkrec-ecapa-voxceleb
- uses [torchaudio](../tool/torchaudio.md) (`tool:torchaudio`): skills/render-box-speech-recognition-detail/SKILL.md:26 names torchaudio
- uses [whisper.cpp](../tool/whisper-cpp.md) (`tool:whisper-cpp`): skills/render-box-speech-recognition-detail/SKILL.md:9 names whisper.cpp
- uses [whisper.cpp-server](../tool/whisper-cpp-server.md) (`tool:whisper-cpp-server`): skills/render-box-speech-recognition-detail/SKILL.md:22 names whisper.cpp server
