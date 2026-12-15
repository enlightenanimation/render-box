# render-box-cinematic-short

Render Box skill · `skill:render-box-cinematic-short`

Coordinate a short scene with people in it as a swarm on one world. Each stage is a branch of a world group (figures, directed voice, faces, motion, lit previs, board and animatic, sound, mix), gated by its ops' metrics and world_perf_check, merged with the typed merges and checked with world_render_diff. Start from the cinematic-short template and its plan. Use it when a scene of characters, dialogue and sound should come out of one consistent world.

- Source: skills/render-box-cinematic-short/SKILL.md

## Links

- uses [audio.dialogue_time](../op/audio.dialogue_time.md) (`op:audio.dialogue_time`): skills/render-box-cinematic-short/SKILL.md:47 names audio.dialogue_time
- uses [audio.direct](../op/audio.direct.md) (`op:audio.direct`): skills/render-box-cinematic-short/SKILL.md:89 names audio.direct
- uses [audio.line_check](../op/audio.line_check.md) (`op:audio.line_check`): skills/render-box-cinematic-short/SKILL.md:89 names audio.line_check
- uses [board.from_previs](../op/board.from_previs.md) (`op:board.from_previs`): skills/render-box-cinematic-short/SKILL.md:94 names board.from_previs
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-cinematic-short/SKILL.md:82 names ffmpeg.run
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-box-cinematic-short/SKILL.md:114 names measure.visual
- uses [mix.build](../op/mix.build.md) (`op:mix.build`): skills/render-box-cinematic-short/SKILL.md:81 names mix.build
- uses [motion.match](../op/motion.match.md) (`op:motion.match`): skills/render-box-cinematic-short/SKILL.md:77 names motion.match
- uses [motion.retarget](../op/motion.retarget.md) (`op:motion.retarget`): skills/render-box-cinematic-short/SKILL.md:77 names motion.retarget
- uses [music.midi](../op/music.midi.md) (`op:music.midi`): skills/render-box-cinematic-short/SKILL.md:95 names music.midi
- uses [previs.render](../op/previs.render.md) (`op:previs.render`): skills/render-box-cinematic-short/SKILL.md:93 names previs.render
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-cinematic-short/SKILL.md:107 names sandbox.run
- uses [sound.cues](../op/sound.cues.md) (`op:sound.cues`): skills/render-box-cinematic-short/SKILL.md:95 names sound.cues
- uses [sound.measure](../op/sound.measure.md) (`op:sound.measure`): skills/render-box-cinematic-short/SKILL.md:95 names sound.measure
- uses [sound.patch](../op/sound.patch.md) (`op:sound.patch`): skills/render-box-cinematic-short/lessons.md:13 names sound.patch
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-cinematic-short/lessons.md:13 names ffmpeg
- uses [pd](../tool/pd.md) (`tool:pd`): skills/render-box-cinematic-short/lessons.md:13 names pd
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-cinematic-short/SKILL.md:21 names python3

## Linked from

- [Live-action film pipeline](../pipeline/live-action-film.md) (`pipeline:live-action-film`) uses this
