# render-pipeline-vfx-shot

Render Box skill · `skill:render-pipeline-vfx-shot`

The full ordered pipeline for visual-effects work on filmed plates, from script breakdown and shot names through camera and lens data, plate turnover, previs, matchmove, roto and paint, CG and effects, lighting, compositing, studio review and delivery to finishing. Load it when a job has several effects shots, a show or a client turnover; load render-box-vfx-shot-on-footage instead for one quick effect in one clip.

- Source: skills/render-pipeline-vfx-shot/SKILL.md

## Links

- uses [color.ocio_lut](../op/color.ocio_lut.md) (`op:color.ocio_lut`): skills/render-pipeline-vfx-shot/stages/turnover.md:14 names color.ocio_lut
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-pipeline-vfx-shot/stages/turnover.md:15 names ffmpeg.run
- uses [image.geometry](../op/image.geometry.md) (`op:image.geometry`): skills/render-pipeline-vfx-shot/stages/matchmove.md:12 names image.geometry
- uses [image.inpaint](../op/image.inpaint.md) (`op:image.inpaint`): skills/render-pipeline-vfx-shot/stages/prep.md:12 names image.inpaint
- uses [image.perspective](../op/image.perspective.md) (`op:image.perspective`): skills/render-pipeline-vfx-shot/stages/capture.md:13 names image.perspective
- uses [measure.cuts](../op/measure.cuts.md) (`op:measure.cuts`): skills/render-pipeline-vfx-shot/stages/breakdown.md:19 names measure.cuts
- uses [measure.grain](../op/measure.grain.md) (`op:measure.grain`): skills/render-pipeline-vfx-shot/stages/delivery.md:12 names measure.grain
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-pipeline-vfx-shot/SKILL.md:60 names measure.visual
- uses [media.concat](../op/media.concat.md) (`op:media.concat`): skills/render-pipeline-vfx-shot/stages/review.md:14 names media.concat
- uses [media.evidence](../op/media.evidence.md) (`op:media.evidence`): skills/render-pipeline-vfx-shot/stages/breakdown.md:18 names media.evidence
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-pipeline-vfx-shot/stages/breakdown.md:18 names media.probe
- uses [media.transcode](../op/media.transcode.md) (`op:media.transcode`): skills/render-pipeline-vfx-shot/stages/delivery.md:11 names media.transcode
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-pipeline-vfx-shot/stages/delivery.md:12 names media.verify
- uses [real2sim.reconstruct](../op/real2sim.reconstruct.md) (`op:real2sim.reconstruct`): skills/render-pipeline-vfx-shot/stages/matchmove.md:13 names real2sim.reconstruct
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-pipeline-vfx-shot/stages/capture.md:14 names sandbox.run
- uses [splat.proxy](../op/splat.proxy.md) (`op:splat.proxy`): skills/render-pipeline-vfx-shot/stages/matchmove.md:13 names splat.proxy
- uses [video.alpha](../op/video.alpha.md) (`op:video.alpha`): skills/render-pipeline-vfx-shot/stages/delivery.md:8 names video.alpha
- uses [video.camera_solve](../op/video.camera_solve.md) (`op:video.camera_solve`): skills/render-pipeline-vfx-shot/stages/capture.md:15 names video.camera_solve
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-pipeline-vfx-shot/stages/breakdown.md:20 names video.frames
- uses [video.grade](../op/video.grade.md) (`op:video.grade`): skills/render-pipeline-vfx-shot/stages/review.md:14 names video.grade
- uses [video.inpaint](../op/video.inpaint.md) (`op:video.inpaint`): skills/render-pipeline-vfx-shot/stages/prep.md:11 names video.inpaint
- uses [video.matte_refine](../op/video.matte_refine.md) (`op:video.matte_refine`): skills/render-pipeline-vfx-shot/stages/prep.md:9 names video.matte_refine
- uses [video.planar_track](../op/video.planar_track.md) (`op:video.planar_track`): skills/render-pipeline-vfx-shot/stages/matchmove.md:10 names video.planar_track
- uses [video.point_track](../op/video.point_track.md) (`op:video.point_track`): skills/render-pipeline-vfx-shot/stages/matchmove.md:10 names video.point_track
- uses [video.remove_background](../op/video.remove_background.md) (`op:video.remove_background`): skills/render-pipeline-vfx-shot/stages/prep.md:9 names video.remove_background
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): skills/render-pipeline-vfx-shot/stages/prep.md:8 names video.segment
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-pipeline-vfx-shot/stages/matchmove.md:35 names Blender
- uses [boxes](../tool/boxes.md) (`tool:boxes`): skills/render-pipeline-vfx-shot/stages/matchmove.md:13 names boxes
- uses [opencolorio](../tool/opencolorio.md) (`tool:opencolorio`): skills/render-pipeline-vfx-shot/stages/turnover.md:34 names OpenColorIO
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): skills/render-pipeline-vfx-shot/stages/capture.md:14 names OpenCV
