# render-pipeline-live-action-film

Render Box skill · `skill:render-pipeline-live-action-film`

The full ordered pipeline for a live-action film made from camera footage, from script breakdown, schedule and shot list through the workflow plan, the shoot's data and take logs, dailies, the offline edit, conform from camera originals, the mix and delivery. Load it when a person brings or plans filmed footage for a short, a scene, a series episode or a branded film; load render-pipeline-vfx-shot for its effects shots and render-box-social-short-with-captions for a quick social cut.

- Source: skills/render-pipeline-live-action-film/SKILL.md

## Links

- uses [audio.align](../op/audio.align.md) (`op:audio.align`): skills/render-pipeline-live-action-film/stages/dailies.md:13 names audio.align
- uses [audio.clean](../op/audio.clean.md) (`op:audio.clean`): skills/render-pipeline-live-action-film/stages/dailies.md:14 names audio.clean
- uses [audio.measure](../op/audio.measure.md) (`op:audio.measure`): skills/render-pipeline-live-action-film/stages/dailies.md:14 names audio.measure
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-pipeline-live-action-film/stages/dailies.md:14 names audio.transcribe
- uses [board.from_previs](../op/board.from_previs.md) (`op:board.from_previs`): skills/render-pipeline-live-action-film/stages/prep.md:18 names board.from_previs
- uses [color.ocio_lut](../op/color.ocio_lut.md) (`op:color.ocio_lut`): skills/render-pipeline-live-action-film/stages/workflow.md:15 names color.ocio_lut
- uses [measure.cuts](../op/measure.cuts.md) (`op:measure.cuts`): skills/render-pipeline-live-action-film/stages/conform.md:16 names measure.cuts
- uses [measure.grade](../op/measure.grade.md) (`op:measure.grade`): skills/render-pipeline-live-action-film/stages/dailies.md:15 names measure.grade
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-pipeline-live-action-film/stages/conform.md:17 names measure.visual
- uses [media.concat](../op/media.concat.md) (`op:media.concat`): skills/render-pipeline-live-action-film/lessons.md:21 names media.concat
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-pipeline-live-action-film/stages/shoot.md:14 names media.probe
- uses [media.transcode](../op/media.transcode.md) (`op:media.transcode`): skills/render-pipeline-live-action-film/stages/dailies.md:13 names media.transcode
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-pipeline-live-action-film/stages/conform.md:17 names media.verify
- uses [previs.render](../op/previs.render.md) (`op:previs.render`): skills/render-pipeline-live-action-film/stages/prep.md:18 names previs.render
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-pipeline-live-action-film/stages/prep.md:19 names sandbox.run
- uses [typst.compile](../op/typst.compile.md) (`op:typst.compile`): skills/render-pipeline-live-action-film/stages/prep.md:19 names typst.compile
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-pipeline-live-action-film/stages/dailies.md:15 names video.frames
- uses [video.grade](../op/video.grade.md) (`op:video.grade`): skills/render-pipeline-live-action-film/stages/dailies.md:13 names video.grade
- uses [video.transition](../op/video.transition.md) (`op:video.transition`): skills/render-pipeline-live-action-film/stages/conform.md:16 names video.transition
