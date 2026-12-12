# render-box-speech

Render Box skill · `skill:render-box-speech`

Check speaker consistency across takes and align replacement dialogue (ADR). Measure and gate spoken dialogue on Render Box without hearing it (whisper.cpp transcripts with word times, words per second and pauses, pitch contours, Rhubarb mouth cues, audio.clean and consented audio.voice_convert, the lip-sync check). Load it before you pick a take, cut a line into the dialogue stem, drive a mouth, or claim a line says or sounds like what the script asks.

- Source: skills/render-box-speech/SKILL.md

## Links

- uses [audio.adr](../op/audio.adr.md) (`op:audio.adr`): skills/render-box-speech/SKILL.md:101 names audio.adr
- uses [audio.clean](../op/audio.clean.md) (`op:audio.clean`): skills/render-box-speech/SKILL.md:3 names audio.clean
- uses [audio.line_check](../op/audio.line_check.md) (`op:audio.line_check`): skills/render-box-speech/SKILL.md:104 names audio.line_check
- uses [audio.process](../op/audio.process.md) (`op:audio.process`): skills/render-box-speech/SKILL.md:19 names audio.process
- uses [audio.speak](../op/audio.speak.md) (`op:audio.speak`): skills/render-box-speech/SKILL.md:9 names audio.speak
- uses [audio.speaker_match](../op/audio.speaker_match.md) (`op:audio.speaker_match`): skills/render-box-speech/SKILL.md:25 names audio.speaker_match
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-box-speech/SKILL.md:18 names audio.transcribe
- uses [audio.voice_consistency](../op/audio.voice_consistency.md) (`op:audio.voice_consistency`): skills/render-box-speech/SKILL.md:99 names audio.voice_consistency
- uses [audio.voice_convert](../op/audio.voice_convert.md) (`op:audio.voice_convert`): skills/render-box-speech/SKILL.md:3 names audio.voice_convert
- uses [face.from_audio](../op/face.from_audio.md) (`op:face.from_audio`): skills/render-box-speech/SKILL.md:22 names face.from_audio
- uses [face.readback](../op/face.readback.md) (`op:face.readback`): skills/render-box-speech/SKILL.md:88 names face.readback
- uses [human.build](../op/human.build.md) (`op:human.build`): skills/render-box-speech/SKILL.md:87 names human.build
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-speech/SKILL.md:20 names sandbox.run
- uses [deep-filter](../tool/deep-filter.md) (`tool:deep-filter`): skills/render-box-speech/SKILL.md:23 names DeepFilterNet
- uses [librosa](../tool/librosa.md) (`tool:librosa`): skills/render-box-speech/SKILL.md:20 names librosa
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): skills/render-box-speech/SKILL.md:88 names MediaPipe
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-speech/recipes.md:48 names numpy
- uses [openvoice-lite](../tool/openvoice-lite.md) (`tool:openvoice-lite`): skills/render-box-speech/lessons.md:11 names OpenVoice
- uses [openvoice-v2-converter](../tool/openvoice-v2-converter.md) (`tool:openvoice-v2-converter`): skills/render-box-speech/lessons.md:11 names OpenVoice V2
- uses [pillow](../tool/pillow.md) (`tool:pillow`): skills/render-box-speech/recipes.md:49 names PIL
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-box-speech/SKILL.md:21 names pin
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-speech/recipes.md:5 names python3
- uses [rhubarb](../tool/rhubarb.md) (`tool:rhubarb`): skills/render-box-speech/SKILL.md:3 names Rhubarb
- uses [sentencepiece](../tool/sentencepiece.md) (`tool:sentencepiece`): skills/render-box-speech/lessons.md:11 names sentencepiece
- uses [speechbrain](../tool/speechbrain.md) (`tool:speechbrain`): skills/render-box-speech/SKILL.md:28 names speechbrain
- uses [spkrec-ecapa-voxceleb](../tool/spkrec-ecapa-voxceleb.md) (`tool:spkrec-ecapa-voxceleb`): skills/render-box-speech/SKILL.md:29 names spkrec-ecapa-voxceleb
- uses [tone](../tool/tone.md) (`tool:tone`): skills/render-box-speech/SKILL.md:94 names tone
- uses [whisper.cpp](../tool/whisper-cpp.md) (`tool:whisper-cpp`): skills/render-box-speech/SKILL.md:3 names whisper.cpp
