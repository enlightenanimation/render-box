# render-studio-mix

Render Box skill · `skill:render-studio-mix`

Mix a film's dialogue, music, effects and ambience stems into a master on Render Box and pass the measured mix blockers (loudness, peaks, clicks, silence, intelligibility, ducking, sync, mono, bandwidth) before anyone votes. Load it after picture lock (R3) and the score stage, when the stems exist, and whenever a stem or the cut changes.

- Source: skills/render-studio-mix/SKILL.md
- Also called: mix character, mix style, 声音风格, 混音风格

## Links

- uses [audio.clean](../op/audio.clean.md) (`op:audio.clean`): skills/render-studio-mix/SKILL.md:11 names audio.clean
- uses [audio.line_check](../op/audio.line_check.md) (`op:audio.line_check`): skills/render-studio-mix/kinds.md:8 names audio.line_check
- uses [audio.loudness](../op/audio.loudness.md) (`op:audio.loudness`): skills/render-studio-mix/kinds.md:8 names audio.loudness
- uses [audio.process](../op/audio.process.md) (`op:audio.process`): skills/render-studio-mix/SKILL.md:44 names audio.process
- uses [audio.speak](../op/audio.speak.md) (`op:audio.speak`): skills/render-studio-mix/kinds.md:8 names audio.speak
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-studio-mix/SKILL.md:35 names audio.transcribe
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-studio-mix/SKILL.md:46 names ffmpeg.run
- uses [mix.build](../op/mix.build.md) (`op:mix.build`): skills/render-studio-mix/kinds.md:8 names mix.build
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-studio-mix/SKILL.md:41 names sandbox.run
- uses [score.from_cuts](../op/score.from_cuts.md) (`op:score.from_cuts`): skills/render-studio-mix/kinds.md:8 names score.from_cuts
- uses [sound.cues](../op/sound.cues.md) (`op:sound.cues`): skills/render-studio-mix/kinds.md:8 names sound.cues
- uses [sound.design](../op/sound.design.md) (`op:sound.design`): skills/render-studio-mix/kinds.md:9 names sound.design
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-studio-mix/SKILL.md:45 names ffmpeg

## Linked from

- [3D animated film pipeline](../pipeline/animated-3d-film.md) (`pipeline:animated-3d-film`) uses this
- [Anime studio production pipeline](../pipeline/anime-studio.md) (`pipeline:anime-studio`) uses this
- [Commercial pipeline](../pipeline/commercial.md) (`pipeline:commercial`) uses this
- [Cut-out and rigged 2D pipeline](../pipeline/cut-out-2d.md) (`pipeline:cut-out-2d`) uses this
- [Documentary and explainer pipeline](../pipeline/documentary-explainer.md) (`pipeline:documentary-explainer`) uses this
- [Real-time and game cinematics pipeline](../pipeline/game-cinematics.md) (`pipeline:game-cinematics`) uses this
- [Hand-drawn 2D animation pipeline](../pipeline/hand-drawn-2d.md) (`pipeline:hand-drawn-2d`) uses this
- [Live-action film pipeline](../pipeline/live-action-film.md) (`pipeline:live-action-film`) uses this
- [Motion graphics studio pipeline](../pipeline/motion-graphics.md) (`pipeline:motion-graphics`) uses this
- [Product visualisation pipeline](../pipeline/product-viz.md) (`pipeline:product-viz`) uses this
- [Stop motion pipeline](../pipeline/stop-motion.md) (`pipeline:stop-motion`) uses this
