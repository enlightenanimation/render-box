# render-pipeline-led-wall-virtual-production

Render Box skill · `skill:render-pipeline-led-wall-virtual-production`

The full ordered pipeline for virtual production on an LED wall (in-camera VFX), from scope and the virtual art department through plate capture specs, virtual scout and techvis, wall-to-camera colour calibration, content ingest, pre-light, the shoot and dailies. Render Box makes the software parts - wall content, techvis, calibration analysis, a simulated through-the-camera test and the dailies check - and writes the specs for the parts done on a stage. Load it for any LED-volume, ICVFX or projected-background job; load render-pipeline-vfx-shot when the effect is added after the shoot.

- Source: skills/render-pipeline-led-wall-virtual-production/SKILL.md

## Links

- uses [blender.preview](../op/blender.preview.md) (`op:blender.preview`): skills/render-pipeline-led-wall-virtual-production/stages/prelight.md:16 names blender.preview
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-pipeline-led-wall-virtual-production/stages/plates.md:14 names blender.render
- uses [board.from_previs](../op/board.from_previs.md) (`op:board.from_previs`): skills/render-pipeline-led-wall-virtual-production/stages/visualisation.md:14 names board.from_previs
- uses [color.ocio_lut](../op/color.ocio_lut.md) (`op:color.ocio_lut`): skills/render-pipeline-led-wall-virtual-production/stages/calibration.md:17 names color.ocio_lut
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-pipeline-led-wall-virtual-production/stages/prelight.md:17 names ffmpeg.run
- uses [glsl.render](../op/glsl.render.md) (`op:glsl.render`): skills/render-pipeline-led-wall-virtual-production/stages/vad.md:15 names glsl.render
- uses [image.lift_to_splat](../op/image.lift_to_splat.md) (`op:image.lift_to_splat`): skills/render-pipeline-led-wall-virtual-production/stages/vad.md:11 names image.lift_to_splat
- uses [matte.render](../op/matte.render.md) (`op:matte.render`): skills/render-pipeline-led-wall-virtual-production/stages/vad.md:10 names matte.render
- uses [measure.grade](../op/measure.grade.md) (`op:measure.grade`): skills/render-pipeline-led-wall-virtual-production/stages/calibration.md:15 names measure.grade
- uses [measure.text_match](../op/measure.text_match.md) (`op:measure.text_match`): skills/render-pipeline-led-wall-virtual-production/stages/vad.md:16 names measure.text_match
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-pipeline-led-wall-virtual-production/stages/prelight.md:17 names measure.visual
- uses [media.evidence](../op/media.evidence.md) (`op:media.evidence`): skills/render-pipeline-led-wall-virtual-production/stages/dailies.md:10 names media.evidence
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-pipeline-led-wall-virtual-production/stages/calibration.md:15 names media.probe
- uses [media.transcode](../op/media.transcode.md) (`op:media.transcode`): skills/render-pipeline-led-wall-virtual-production/stages/ingest.md:13 names media.transcode
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-pipeline-led-wall-virtual-production/stages/ingest.md:15 names media.verify
- uses [previs.render](../op/previs.render.md) (`op:previs.render`): skills/render-pipeline-led-wall-virtual-production/stages/visualisation.md:16 names previs.render
- uses [procgen.terrain](../op/procgen.terrain.md) (`op:procgen.terrain`): skills/render-pipeline-led-wall-virtual-production/stages/vad.md:15 names procgen.terrain
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-pipeline-led-wall-virtual-production/stages/calibration.md:16 names sandbox.run
- uses [splat.camera_path](../op/splat.camera_path.md) (`op:splat.camera_path`): skills/render-pipeline-led-wall-virtual-production/stages/visualisation.md:17 names splat.camera_path
- uses [splat.train](../op/splat.train.md) (`op:splat.train`): skills/render-pipeline-led-wall-virtual-production/stages/vad.md:11 names splat.train
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-pipeline-led-wall-virtual-production/stages/calibration.md:15 names video.frames
- uses [video.grade](../op/video.grade.md) (`op:video.grade`): skills/render-pipeline-led-wall-virtual-production/stages/ingest.md:13 names video.grade
- uses [video.grade_match](../op/video.grade_match.md) (`op:video.grade_match`): skills/render-pipeline-led-wall-virtual-production/stages/dailies.md:12 names video.grade_match
- uses [video.matte_refine](../op/video.matte_refine.md) (`op:video.matte_refine`): skills/render-pipeline-led-wall-virtual-production/stages/prelight.md:16 names video.matte_refine
- uses [video.relight](../op/video.relight.md) (`op:video.relight`): skills/render-pipeline-led-wall-virtual-production/stages/prelight.md:16 names video.relight
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): skills/render-pipeline-led-wall-virtual-production/stages/prelight.md:16 names video.segment
- uses [video.stabilize](../op/video.stabilize.md) (`op:video.stabilize`): skills/render-pipeline-led-wall-virtual-production/stages/plates.md:13 names video.stabilize
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-pipeline-led-wall-virtual-production/stages/vad.md:7 names Blender
- uses [opencolorio](../tool/opencolorio.md) (`tool:opencolorio`): skills/render-pipeline-led-wall-virtual-production/SKILL.md:78 names OpenColorIO
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): skills/render-pipeline-led-wall-virtual-production/stages/plates.md:14 names OpenCV
