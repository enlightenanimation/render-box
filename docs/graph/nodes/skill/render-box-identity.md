# render-box-identity

Render Box skill · `skill:render-box-identity`

Face swap, voice cloning from recorded performances, human identity alignment and motion capture. Use video.face_replace, video.face_match, audio.voice_convert, audio.speaker_match and video.mocap with documented consent. Clean dialogue with audio.clean and review continuity before delivery.

- Source: skills/render-box-identity/SKILL.md
- Also called: Chatterbox Nano, LivePortrait expression transfer, OpenVoice V2 conversion, cast continuity, consented voice transfer, facial landmark alignment, 人声克隆, 人脸对齐, 角色一致性

## Links

- uses [audio.clean](../op/audio.clean.md) (`op:audio.clean`): skills/render-box-identity/SKILL.md:3 names audio.clean
- uses [audio.speaker_match](../op/audio.speaker_match.md) (`op:audio.speaker_match`): skills/render-box-identity/SKILL.md:3 names audio.speaker_match
- uses [audio.voice_convert](../op/audio.voice_convert.md) (`op:audio.voice_convert`): skills/render-box-identity/SKILL.md:3 names audio.voice_convert
- uses [measure.motion](../op/measure.motion.md) (`op:measure.motion`): skills/render-box-identity/SKILL.md:74 names measure.motion
- uses [video.face_match](../op/video.face_match.md) (`op:video.face_match`): skills/render-box-identity/SKILL.md:3 names video.face_match
- uses [video.face_replace](../op/video.face_replace.md) (`op:video.face_replace`): skills/render-box-identity/SKILL.md:3 names video.face_replace
- uses [video.lip_sync](../op/video.lip_sync.md) (`op:video.lip_sync`): skills/render-box-identity/SKILL.md:150 names video.lip_sync
- uses [video.mocap](../op/video.mocap.md) (`op:video.mocap`): skills/render-box-identity/SKILL.md:3 names video.mocap
- uses [video.portrait_animate](../op/video.portrait_animate.md) (`op:video.portrait_animate`): skills/render-box-identity/SKILL.md:154 names video.portrait_animate
- uses [video.pose_track](../op/video.pose_track.md) (`op:video.pose_track`): skills/render-box-identity/SKILL.md:75 names video.pose_track
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): skills/render-box-identity/SKILL.md:105 names video.segment
- uses [deep-filter](../tool/deep-filter.md) (`tool:deep-filter`): skills/render-box-identity/SKILL.md:142 names deep-filter
- uses [librosa](../tool/librosa.md) (`tool:librosa`): skills/render-box-identity/voice_nano.md:47 names librosa
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): skills/render-box-identity/face_swap.md:9 names MediaPipe
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-identity/portrait_matte.md:9 names numpy
- uses [onnxruntime](../tool/onnxruntime.md) (`tool:onnxruntime`): skills/render-box-identity/portrait_matte.md:9 names ONNX Runtime
- uses [openvoice-lite](../tool/openvoice-lite.md) (`tool:openvoice-lite`): skills/render-box-identity/voice_clone.md:4 names OpenVoice
- uses [openvoice-v2-converter](../tool/openvoice-v2-converter.md) (`tool:openvoice-v2-converter`): skills/render-box-identity/voice_clone.md:4 names OpenVoice V2
- uses [pillow](../tool/pillow.md) (`tool:pillow`): skills/render-box-identity/portrait_matte.md:9 names Pillow
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-box-identity/voice_nano.md:29 names pin
- uses [pyloudnorm](../tool/pyloudnorm.md) (`tool:pyloudnorm`): skills/render-box-identity/voice_nano.md:49 names pyloudnorm
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-identity/face_swap.md:20 names python3
- uses [sface-2021dec](../tool/sface-2021dec.md) (`tool:sface-2021dec`): skills/render-box-identity/face_swap.md:11 names SFace
- uses [speechbrain](../tool/speechbrain.md) (`tool:speechbrain`): skills/render-box-identity/voice_clone.md:25 names speechbrain
- uses [tone](../tool/tone.md) (`tool:tone`): skills/render-box-identity/SKILL.md:30 names tone
- uses [torch](../tool/torch.md) (`tool:torch`): skills/render-box-identity/voice_nano.md:23 names PyTorch
- uses [torchaudio](../tool/torchaudio.md) (`tool:torchaudio`): skills/render-box-identity/voice_nano.md:46 names torchaudio
- uses [transformers](../tool/transformers.md) (`tool:transformers`): skills/render-box-identity/voice_nano.md:47 names transformers
- uses [yunet-2023mar](../tool/yunet-2023mar.md) (`tool:yunet-2023mar`): skills/render-box-identity/face_swap.md:11 names YuNet
