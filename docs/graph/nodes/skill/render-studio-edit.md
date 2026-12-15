# render-studio-edit

Render Box skill · `skill:render-studio-edit`

Cut a staged film in three named rounds (assembly, rough, fine and lock) as OpenTimelineIO files on Render Box, measuring every cut and keeping a round only when it beats the one before. Load it once shots and takes exist and the animatic is locked, and again whenever the edit is reopened.

- Source: skills/render-studio-edit/SKILL.md

## Links

- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-studio-edit/SKILL.md:62 names audio.transcribe
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-studio-edit/SKILL.md:52 names ffmpeg.run
- uses [measure.cuts](../op/measure.cuts.md) (`op:measure.cuts`): skills/render-studio-edit/kinds.md:8 names measure.cuts
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-studio-edit/SKILL.md:140 names measure.visual
- uses [media.concat](../op/media.concat.md) (`op:media.concat`): skills/render-studio-edit/kinds.md:8 names media.concat
- uses [music.beats](../op/music.beats.md) (`op:music.beats`): skills/render-studio-edit/kinds.md:11 names music.beats
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-studio-edit/SKILL.md:59 names sandbox.run
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-studio-edit/SKILL.md:73 names video.frames
- uses [video.transition](../op/video.transition.md) (`op:video.transition`): skills/render-studio-edit/kinds.md:8 names video.transition
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-studio-edit/SKILL.md:61 names ffmpeg
- uses [opentimelineio](../tool/opentimelineio.md) (`tool:opentimelineio`): skills/render-studio-edit/SKILL.md:3 names OpenTimelineIO
- uses [scenedetect](../tool/scenedetect.md) (`tool:scenedetect`): skills/render-studio-edit/SKILL.md:60 names PySceneDetect

## Linked from

- [3D animated film pipeline](../pipeline/animated-3d-film.md) (`pipeline:animated-3d-film`) uses this
- [Anime studio production pipeline](../pipeline/anime-studio.md) (`pipeline:anime-studio`) uses this
- [Architectural visualisation pipeline](../pipeline/archviz.md) (`pipeline:archviz`) uses this
- [Commercial pipeline](../pipeline/commercial.md) (`pipeline:commercial`) uses this
- [Cut-out and rigged 2D pipeline](../pipeline/cut-out-2d.md) (`pipeline:cut-out-2d`) uses this
- [Documentary and explainer pipeline](../pipeline/documentary-explainer.md) (`pipeline:documentary-explainer`) uses this
- [Real-time and game cinematics pipeline](../pipeline/game-cinematics.md) (`pipeline:game-cinematics`) uses this
- [Hand-drawn 2D animation pipeline](../pipeline/hand-drawn-2d.md) (`pipeline:hand-drawn-2d`) uses this
- [Live-action film pipeline](../pipeline/live-action-film.md) (`pipeline:live-action-film`) uses this
- [Music video pipeline](../pipeline/music-video.md) (`pipeline:music-video`) uses this
- [Product visualisation pipeline](../pipeline/product-viz.md) (`pipeline:product-viz`) uses this
- [Stop motion pipeline](../pipeline/stop-motion.md) (`pipeline:stop-motion`) uses this
