# render-studio-shots

Render Box skill · `skill:render-studio-shots`

Make each shot of a staged film by its route (A in-engine Cycles, B MiniMax H3 with references, C Gemini Omni from first and last frames, E hybrid, 2D page), as several takes checked against anchors, previs camera, neighbours and budget before a vote picks one. Load it for stage 13, after the anchor frames have passed their gate.

- Source: skills/render-studio-shots/SKILL.md

## Links

- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-studio-shots/SKILL.md:56 names audio.transcribe
- uses [blender.preview](../op/blender.preview.md) (`op:blender.preview`): skills/render-studio-shots/SKILL.md:53 names blender.preview
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-studio-shots/SKILL.md:37 names blender.render
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-studio-shots/SKILL.md:37 names ffmpeg.run
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-studio-shots/SKILL.md:66 names measure.visual
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-studio-shots/SKILL.md:63 names media.probe
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-studio-shots/SKILL.md:61 names media.verify
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-studio-shots/SKILL.md:62 names sandbox.run
- uses [video.face_match](../op/video.face_match.md) (`op:video.face_match`): skills/render-studio-shots/SKILL.md:91 names video.face_match
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-studio-shots/SKILL.md:64 names video.frames
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-studio-shots/SKILL.md:41 names web.capture
- uses [depth-anything-v2-small](../tool/depth-anything-v2-small.md) (`tool:depth-anything-v2-small`): skills/render-studio-shots/SKILL.md:40 names Depth Anything V2 Small
- uses [face_landmarker.task](../tool/face-landmarker-task.md) (`tool:face-landmarker-task`): skills/render-studio-shots/SKILL.md:92 names Face Landmarker
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-studio-shots/SKILL.md:62 names ffprobe
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): skills/render-studio-shots/SKILL.md:90 names MediaPipe
- uses [sface-2021dec](../tool/sface-2021dec.md) (`tool:sface-2021dec`): skills/render-studio-shots/SKILL.md:91 names SFace
- uses [yunet-2023mar](../tool/yunet-2023mar.md) (`tool:yunet-2023mar`): skills/render-studio-shots/SKILL.md:91 names YuNet

## Linked from

- [HeyGen MCP](../project/heygen-mcp.md) (`project:heygen-mcp`) alternative to this
