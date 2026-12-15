# render-box-identity

Render Box skill · `skill:render-box-identity`

Face swap, voice cloning from recorded performances, human identity alignment and motion capture. Use video.face_replace, video.face_match, audio.voice_convert, audio.speaker_match and video.mocap with documented consent. Clean dialogue with audio.clean and review continuity before delivery.

- Source: skills/render-box-identity/SKILL.md
- Also called: Chatterbox Nano, LivePortrait expression transfer, OpenVoice V2 conversion, cast continuity, consented voice transfer, facial landmark alignment, human identity alignment, 人声克隆, 人脸对齐, 角色一致性
- 'human identity alignment' also names, in rank order: `op:video.face_match`

## Links

- uses [audio.clean](../op/audio.clean.md) (`op:audio.clean`): skills/render-box-identity/SKILL.md:3 names audio.clean
- uses [audio.dialogue_time](../op/audio.dialogue_time.md) (`op:audio.dialogue_time`): skills/render-box-identity/lane-voice-clone.md:49 names audio.dialogue_time
- uses [audio.direct](../op/audio.direct.md) (`op:audio.direct`): skills/render-box-identity/lane-voice-clone.md:13 names audio.direct
- uses [audio.line_check](../op/audio.line_check.md) (`op:audio.line_check`): skills/render-box-identity/lane-voice-clone.md:57 names audio.line_check
- uses [audio.speak](../op/audio.speak.md) (`op:audio.speak`): skills/render-box-identity/lane-voice-clone.md:12 names audio.speak
- uses [audio.speaker_match](../op/audio.speaker_match.md) (`op:audio.speaker_match`): skills/render-box-identity/SKILL.md:3 names audio.speaker_match
- uses [audio.voice_clone](../op/audio.voice_clone.md) (`op:audio.voice_clone`): skills/render-box-identity/SKILL.md:47 names audio.voice_clone
- uses [audio.voice_consistency](../op/audio.voice_consistency.md) (`op:audio.voice_consistency`): skills/render-box-identity/lane-human-identity-alignment.md:13 names audio.voice_consistency
- uses [audio.voice_convert](../op/audio.voice_convert.md) (`op:audio.voice_convert`): skills/render-box-identity/SKILL.md:3 names audio.voice_convert
- uses [audio.watermark](../op/audio.watermark.md) (`op:audio.watermark`): skills/render-box-identity/lane-voice-clone.md:27 names audio.watermark
- uses [face.from_audio](../op/face.from_audio.md) (`op:face.from_audio`): skills/render-box-identity/people_on_demand.md:28 names face.from_audio
- uses [face.head_fit](../op/face.head_fit.md) (`op:face.head_fit`): skills/render-box-identity/SKILL.md:60 names face.head_fit
- uses [face.readback](../op/face.readback.md) (`op:face.readback`): skills/render-box-identity/people_on_demand.md:14 names face.readback
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-identity/lane-face-clone.md:34 names ffmpeg.run
- uses [measure.motion](../op/measure.motion.md) (`op:measure.motion`): skills/render-box-identity/SKILL.md:58 names measure.motion
- uses [media.credentials](../op/media.credentials.md) (`op:media.credentials`): skills/render-box-identity/lane-face-clone.md:20 names media.credentials
- uses [media.evidence](../op/media.evidence.md) (`op:media.evidence`): skills/render-box-identity/lane-face-clone.md:42 names media.evidence
- uses [media.join](../op/media.join.md) (`op:media.join`): skills/render-box-identity/lane-voice-clone.md:49 names media.join
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-box-identity/lane-face-clone.md:42 names media.verify
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-identity/procedure.md:6 names sandbox.run
- uses [video.face_match](../op/video.face_match.md) (`op:video.face_match`): skills/render-box-identity/SKILL.md:3 names video.face_match
- uses [video.face_replace](../op/video.face_replace.md) (`op:video.face_replace`): skills/render-box-identity/SKILL.md:3 names video.face_replace
- uses [video.face_restore](../op/video.face_restore.md) (`op:video.face_restore`): skills/render-box-identity/lane-human-identity-alignment.md:22 names video.face_restore
- uses [video.face_swap](../op/video.face_swap.md) (`op:video.face_swap`): skills/render-box-identity/SKILL.md:43 names video.face_swap
- uses [video.grade_match](../op/video.grade_match.md) (`op:video.grade_match`): skills/render-box-identity/lane-human-identity-alignment.md:15 names video.grade_match
- uses [video.hand_repair](../op/video.hand_repair.md) (`op:video.hand_repair`): skills/render-box-identity/people_on_demand.md:28 names video.hand_repair
- uses [video.lip_sync](../op/video.lip_sync.md) (`op:video.lip_sync`): skills/render-box-identity/SKILL.md:129 names video.lip_sync
- uses [video.lip_sync.sharp](../op/video.lip_sync.sharp.md) (`op:video.lip_sync.sharp`): skills/render-box-identity/SKILL.md:135 names video.lip_sync.sharp
- uses [video.mocap](../op/video.mocap.md) (`op:video.mocap`): skills/render-box-identity/SKILL.md:3 names video.mocap
- uses [video.portrait_animate](../op/video.portrait_animate.md) (`op:video.portrait_animate`): skills/render-box-identity/SKILL.md:129 names video.portrait_animate
- uses [video.portrait_speak](../op/video.portrait_speak.md) (`op:video.portrait_speak`): skills/render-box-identity/SKILL.md:47 names video.portrait_speak
- uses [video.pose_track](../op/video.pose_track.md) (`op:video.pose_track`): skills/render-box-identity/SKILL.md:59 names video.pose_track
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): skills/render-box-identity/SKILL.md:90 names video.segment
- uses [video.upscale](../op/video.upscale.md) (`op:video.upscale`): skills/render-box-identity/lane-human-identity-alignment.md:15 names video.upscale
- uses [audioseal](../tool/audioseal.md) (`tool:audioseal`): skills/render-box-identity/lane-voice-clone.md:27 names audioseal
- uses [c2pa-python](../tool/c2pa-python.md) (`tool:c2pa-python`): skills/render-box-identity/lane-face-clone.md:20 names c2pa-python
- uses [deep-filter](../tool/deep-filter.md) (`tool:deep-filter`): skills/render-box-identity/SKILL.md:124 names deep-filter
- uses [face_landmarker.task](../tool/face-landmarker-task.md) (`tool:face-landmarker-task`): skills/render-box-identity/SKILL.md:60 names Face Landmarker
- uses [librosa](../tool/librosa.md) (`tool:librosa`): skills/render-box-identity/voice_nano.md:47 names librosa
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): skills/render-box-identity/SKILL.md:60 names MediaPipe
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-identity/portrait_matte.md:9 names numpy
- uses [onnxruntime](../tool/onnxruntime.md) (`tool:onnxruntime`): skills/render-box-identity/portrait_matte.md:9 names ONNX Runtime
- uses [openvoice-lite](../tool/openvoice-lite.md) (`tool:openvoice-lite`): skills/render-box-identity/lane-voice-clone.md:11 names OpenVoice
- uses [openvoice-v2-converter](../tool/openvoice-v2-converter.md) (`tool:openvoice-v2-converter`): skills/render-box-identity/lane-voice-clone.md:11 names OpenVoice V2
- uses [pillow](../tool/pillow.md) (`tool:pillow`): skills/render-box-identity/portrait_matte.md:9 names Pillow
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-box-identity/voice_nano.md:29 names pin
- uses [pyloudnorm](../tool/pyloudnorm.md) (`tool:pyloudnorm`): skills/render-box-identity/voice_nano.md:49 names pyloudnorm
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-identity/face_swap.md:20 names python3
- uses [sface-2021dec](../tool/sface-2021dec.md) (`tool:sface-2021dec`): skills/render-box-identity/face_swap.md:11 names SFace
- uses [speechbrain](../tool/speechbrain.md) (`tool:speechbrain`): skills/render-box-identity/voice_clone.md:25 names speechbrain
- uses [torch](../tool/torch.md) (`tool:torch`): skills/render-box-identity/voice_nano.md:23 names PyTorch
- uses [torchaudio](../tool/torchaudio.md) (`tool:torchaudio`): skills/render-box-identity/voice_nano.md:46 names torchaudio
- uses [transformers](../tool/transformers.md) (`tool:transformers`): skills/render-box-identity/voice_nano.md:47 names transformers
- uses [yunet-2023mar](../tool/yunet-2023mar.md) (`tool:yunet-2023mar`): skills/render-box-identity/face_swap.md:11 names YuNet
