# render-studio-grade-deliver

Render Box skill · `skill:render-studio-grade-deliver`

Give a finished cut one display-space grade across every route (in-engine renders and generated video alike), conform it at full size with the locked mix, encode the deliverable, and rerun every gate on the delivered bytes. Load it after the mix is locked, and whenever the cut, the mix or a shot changes after delivery.

- Source: skills/render-studio-grade-deliver/SKILL.md

## Links

- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-studio-grade-deliver/SKILL.md:76 names blender.render
- uses [color.film_lut](../op/color.film_lut.md) (`op:color.film_lut`): skills/render-studio-grade-deliver/SKILL.md:142 names color.film_lut
- uses [color.ocio_lut](../op/color.ocio_lut.md) (`op:color.ocio_lut`): skills/render-studio-grade-deliver/SKILL.md:80 names color.ocio_lut
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-studio-grade-deliver/SKILL.md:39 names ffmpeg.run
- uses [image.convert](../op/image.convert.md) (`op:image.convert`): skills/render-studio-grade-deliver/field-notes.md:80 names image.convert
- uses [image.edit](../op/image.edit.md) (`op:image.edit`): skills/render-studio-grade-deliver/lane-color-grading.md:15 names image.edit
- uses [image.film_look](../op/image.film_look.md) (`op:image.film_look`): skills/render-studio-grade-deliver/SKILL.md:84 names image.film_look
- uses [image.print_export](../op/image.print_export.md) (`op:image.print_export`): skills/render-studio-grade-deliver/SKILL.md:84 names image.print_export
- uses [image.segment](../op/image.segment.md) (`op:image.segment`): skills/render-studio-grade-deliver/field-notes.md:16 names image.segment
- uses [lottie.render](../op/lottie.render.md) (`op:lottie.render`): skills/render-studio-grade-deliver/kinds.md:13 names lottie.render
- uses [measure.grade](../op/measure.grade.md) (`op:measure.grade`): skills/render-studio-grade-deliver/SKILL.md:84 names measure.grade
- uses [measure.grain](../op/measure.grain.md) (`op:measure.grain`): skills/render-studio-grade-deliver/kinds.md:11 names measure.grain
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-studio-grade-deliver/SKILL.md:80 names measure.visual
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-studio-grade-deliver/SKILL.md:39 names media.probe
- uses [media.transcode](../op/media.transcode.md) (`op:media.transcode`): skills/render-studio-grade-deliver/SKILL.md:65 names media.transcode
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-studio-grade-deliver/SKILL.md:70 names media.verify
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-studio-grade-deliver/SKILL.md:47 names sandbox.run
- uses [video.alpha](../op/video.alpha.md) (`op:video.alpha`): skills/render-studio-grade-deliver/kinds.md:11 names video.alpha
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-studio-grade-deliver/SKILL.md:45 names video.frames
- uses [video.grade](../op/video.grade.md) (`op:video.grade`): skills/render-studio-grade-deliver/SKILL.md:80 names video.grade
- uses [video.grade_match](../op/video.grade_match.md) (`op:video.grade_match`): skills/render-studio-grade-deliver/SKILL.md:127 names video.grade_match
- uses [video.interpolate](../op/video.interpolate.md) (`op:video.interpolate`): skills/render-studio-grade-deliver/SKILL.md:130 names video.interpolate
- uses [video.reframe](../op/video.reframe.md) (`op:video.reframe`): skills/render-studio-grade-deliver/kinds.md:9 names video.reframe
- uses [video.relight](../op/video.relight.md) (`op:video.relight`): skills/render-studio-grade-deliver/field-notes.md:16 names video.relight
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): skills/render-studio-grade-deliver/field-notes.md:16 names video.segment
- uses [video.upscale](../op/video.upscale.md) (`op:video.upscale`): skills/render-studio-grade-deliver/SKILL.md:130 names video.upscale
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-studio-grade-deliver/SKILL.md:37 names Blender
- uses [colour-science](../tool/colour-science.md) (`tool:colour-science`): skills/render-studio-grade-deliver/lane-color-grading.md:35 names colour-science
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-studio-grade-deliver/SKILL.md:52 names ffmpeg
- uses [llvmlite](../tool/llvmlite.md) (`tool:llvmlite`): skills/render-studio-grade-deliver/SKILL.md:144 names llvmlite
- uses [numba](../tool/numba.md) (`tool:numba`): skills/render-studio-grade-deliver/SKILL.md:144 names numba
- uses [opencolorio](../tool/opencolorio.md) (`tool:opencolorio`): skills/render-studio-grade-deliver/SKILL.md:21 names OpenColorIO
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): skills/render-studio-grade-deliver/lane-color-grading.md:38 names OpenCV
- uses [openh264](../tool/openh264.md) (`tool:openh264`): skills/render-studio-grade-deliver/SKILL.md:31 names OpenH264
- uses [openimageio](../tool/openimageio.md) (`tool:openimageio`): skills/render-studio-grade-deliver/lane-color-grading.md:38 names OpenImageIO
- uses [pillow-lut](../tool/pillow-lut.md) (`tool:pillow-lut`): skills/render-studio-grade-deliver/lane-color-grading.md:33 names pillow-lut
- uses [spectral_film_lut](../tool/spectral-film-lut.md) (`tool:spectral-film-lut`): skills/render-studio-grade-deliver/SKILL.md:144 names spectral_film_lut
- uses [vmaf](../tool/vmaf.md) (`tool:vmaf`): skills/render-studio-grade-deliver/SKILL.md:21 names vmaf

## Linked from

- [3D animated film pipeline](../pipeline/animated-3d-film.md) (`pipeline:animated-3d-film`) uses this
- [Anime studio production pipeline](../pipeline/anime-studio.md) (`pipeline:anime-studio`) uses this
- [Architectural visualisation pipeline](../pipeline/archviz.md) (`pipeline:archviz`) uses this
- [Commercial pipeline](../pipeline/commercial.md) (`pipeline:commercial`) uses this
- [Cut-out and rigged 2D pipeline](../pipeline/cut-out-2d.md) (`pipeline:cut-out-2d`) uses this
- [Data and infographic desk pipeline](../pipeline/data-infographic.md) (`pipeline:data-infographic`) uses this
- [Documentary and explainer pipeline](../pipeline/documentary-explainer.md) (`pipeline:documentary-explainer`) uses this
- [Real-time and game cinematics pipeline](../pipeline/game-cinematics.md) (`pipeline:game-cinematics`) uses this
- [Hand-drawn 2D animation pipeline](../pipeline/hand-drawn-2d.md) (`pipeline:hand-drawn-2d`) uses this
- [Live-action film pipeline](../pipeline/live-action-film.md) (`pipeline:live-action-film`) uses this
- [Motion graphics studio pipeline](../pipeline/motion-graphics.md) (`pipeline:motion-graphics`) uses this
- [Music video pipeline](../pipeline/music-video.md) (`pipeline:music-video`) uses this
- [Product visualisation pipeline](../pipeline/product-viz.md) (`pipeline:product-viz`) uses this
- [Stop motion pipeline](../pipeline/stop-motion.md) (`pipeline:stop-motion`) uses this
- [VFX shot work pipeline](../pipeline/vfx-shot.md) (`pipeline:vfx-shot`) uses this
