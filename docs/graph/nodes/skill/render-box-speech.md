# render-box-speech

Render Box skill · `skill:render-box-speech`

Check speaker consistency across takes and align replacement dialogue (ADR). Measure and gate spoken dialogue on Render Box without hearing it (whisper.cpp transcripts with word times, words per second and pauses, pitch contours, Rhubarb mouth cues, audio.clean and consented audio.voice_convert, the lip-sync check). Load it before you pick a take, cut a line into the dialogue stem, drive a mouth, or claim a line says or sounds like what the script asks.

- Source: skills/render-box-speech/SKILL.md

## Links

- uses [audio.adr](../op/audio.adr.md) (`op:audio.adr`): skills/render-box-speech/SKILL.md:101 names audio.adr
- uses [audio.clean](../op/audio.clean.md) (`op:audio.clean`): skills/render-box-speech/SKILL.md:3 names audio.clean
- uses [audio.dialogue_time](../op/audio.dialogue_time.md) (`op:audio.dialogue_time`): skills/render-box-speech/lane-lip-sync.md:15 names audio.dialogue_time
- uses [audio.direct](../op/audio.direct.md) (`op:audio.direct`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:17 names audio.direct
- uses [audio.fx](../op/audio.fx.md) (`op:audio.fx`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:30 names audio.fx
- uses [audio.line_check](../op/audio.line_check.md) (`op:audio.line_check`): skills/render-box-speech/SKILL.md:104 names audio.line_check
- uses [audio.measure](../op/audio.measure.md) (`op:audio.measure`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:75 names audio.measure
- uses [audio.process](../op/audio.process.md) (`op:audio.process`): skills/render-box-speech/SKILL.md:19 names audio.process
- uses [audio.separate](../op/audio.separate.md) (`op:audio.separate`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:28 names audio.separate
- uses [audio.speak](../op/audio.speak.md) (`op:audio.speak`): skills/render-box-speech/SKILL.md:9 names audio.speak
- uses [audio.speaker_match](../op/audio.speaker_match.md) (`op:audio.speaker_match`): skills/render-box-speech/SKILL.md:25 names audio.speaker_match
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-box-speech/SKILL.md:18 names audio.transcribe
- uses [audio.voice_consistency](../op/audio.voice_consistency.md) (`op:audio.voice_consistency`): skills/render-box-speech/SKILL.md:99 names audio.voice_consistency
- uses [audio.voice_convert](../op/audio.voice_convert.md) (`op:audio.voice_convert`): skills/render-box-speech/SKILL.md:3 names audio.voice_convert
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-box-speech/lane-lip-sync.md:56 names blender.render
- uses [face.from_audio](../op/face.from_audio.md) (`op:face.from_audio`): skills/render-box-speech/SKILL.md:22 names face.from_audio
- uses [face.readback](../op/face.readback.md) (`op:face.readback`): skills/render-box-speech/SKILL.md:88 names face.readback
- uses [face.visemes](../op/face.visemes.md) (`op:face.visemes`): skills/render-box-speech/lane-lip-sync.md:21 names face.visemes
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-speech/lane-lip-sync.md:39 names ffmpeg.run
- uses [human.build](../op/human.build.md) (`op:human.build`): skills/render-box-speech/SKILL.md:87 names human.build
- uses [media.concat](../op/media.concat.md) (`op:media.concat`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:188 names media.concat
- uses [mix.build](../op/mix.build.md) (`op:mix.build`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:13 names mix.build
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-speech/SKILL.md:20 names sandbox.run
- uses [sound.measure](../op/sound.measure.md) (`op:sound.measure`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:75 names sound.measure
- uses [sound.resample](../op/sound.resample.md) (`op:sound.resample`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:19 names sound.resample
- uses [sound.spatial](../op/sound.spatial.md) (`op:sound.spatial`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:18 names sound.spatial
- uses [video.lip_sync](../op/video.lip_sync.md) (`op:video.lip_sync`): skills/render-box-speech/lane-lip-sync.md:11 names video.lip_sync
- uses [video.portrait_animate](../op/video.portrait_animate.md) (`op:video.portrait_animate`): skills/render-box-speech/lane-lip-sync.md:14 names video.portrait_animate
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-box-speech/lane-lip-sync.md:56 names web.capture
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-speech/lane-lip-sync.md:28 names Blender
- uses [cloudpickle](../tool/cloudpickle.md) (`tool:cloudpickle`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:29 names cloudpickle
- uses [deep-filter](../tool/deep-filter.md) (`tool:deep-filter`): skills/render-box-speech/SKILL.md:23 names DeepFilterNet
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:11 names ffmpeg
- uses [inworld-voice-isolation](../tool/inworld-voice-isolation.md) (`tool:inworld-voice-isolation`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:26 names Inworld
- uses [joblib](../tool/joblib.md) (`tool:joblib`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:29 names joblib
- uses [lavasr-denoiser](../tool/lavasr-denoiser.md) (`tool:lavasr-denoiser`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:31 names LavaSR
- uses [lavasr-v2-enhancer](../tool/lavasr-v2-enhancer.md) (`tool:lavasr-v2-enhancer`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:31 names LavaSR
- uses [librosa](../tool/librosa.md) (`tool:librosa`): skills/render-box-speech/SKILL.md:20 names librosa
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): skills/render-box-speech/SKILL.md:88 names MediaPipe
- uses [noisereduce](../tool/noisereduce.md) (`tool:noisereduce`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:29 names noisereduce
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:29 names numpy
- uses [openvoice-lite](../tool/openvoice-lite.md) (`tool:openvoice-lite`): skills/render-box-speech/lessons.md:11 names OpenVoice
- uses [openvoice-v2-converter](../tool/openvoice-v2-converter.md) (`tool:openvoice-v2-converter`): skills/render-box-speech/lessons.md:11 names OpenVoice V2
- uses [pillow](../tool/pillow.md) (`tool:pillow`): skills/render-box-speech/recipes.md:49 names PIL
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-box-speech/SKILL.md:21 names pin
- uses [pyroomacoustics](../tool/pyroomacoustics.md) (`tool:pyroomacoustics`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:29 names pyroomacoustics
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-speech/recipes.md:5 names python3
- uses [rhubarb](../tool/rhubarb.md) (`tool:rhubarb`): skills/render-box-speech/SKILL.md:3 names Rhubarb
- uses [sentencepiece](../tool/sentencepiece.md) (`tool:sentencepiece`): skills/render-box-speech/lessons.md:11 names sentencepiece
- uses [speechbrain](../tool/speechbrain.md) (`tool:speechbrain`): skills/render-box-speech/SKILL.md:28 names speechbrain
- uses [spkrec-ecapa-voxceleb](../tool/spkrec-ecapa-voxceleb.md) (`tool:spkrec-ecapa-voxceleb`): skills/render-box-speech/SKILL.md:29 names spkrec-ecapa-voxceleb
- uses [tqdm](../tool/tqdm.md) (`tool:tqdm`): skills/render-box-speech/lane-voice-cleanup-and-audio-fx.md:29 names tqdm
- uses [wav2vec2-base-960h](../tool/wav2vec2-base-960h.md) (`tool:wav2vec2-base-960h`): skills/render-box-speech/lane-lip-sync.md:22 names wav2vec2-base-960h
- uses [whisper.cpp](../tool/whisper-cpp.md) (`tool:whisper-cpp`): skills/render-box-speech/SKILL.md:3 names whisper.cpp
