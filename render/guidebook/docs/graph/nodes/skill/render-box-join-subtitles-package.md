# render-box-join-subtitles-package

Render Box skill · `skill:render-box-join-subtitles-package`

Join rendered parts into one file with media.join (stream copy or re-encode), attach subtitles as a separate track with ffmpeg.run and audio.transcribe, verify the result with media.verify, and package it for streaming with Shaka Packager. Load it when pieces rendered apart must become one deliverable.

- Source: skills/render-box-join-subtitles-package/SKILL.md

## Links

- uses [audio.process](../op/audio.process.md) (`op:audio.process`): skills/render-box-join-subtitles-package/field-notes.md:10 names audio.process
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-box-join-subtitles-package/SKILL.md:3 names audio.transcribe
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-join-subtitles-package/SKILL.md:3 names ffmpeg.run
- uses [glsl.render](../op/glsl.render.md) (`op:glsl.render`): skills/render-box-join-subtitles-package/field-notes.md:23 names glsl.render
- uses [measure.cuts](../op/measure.cuts.md) (`op:measure.cuts`): skills/render-box-join-subtitles-package/field-notes.md:10 names measure.cuts
- uses [measure.replay](../op/measure.replay.md) (`op:measure.replay`): skills/render-box-join-subtitles-package/field-notes.md:17 names measure.replay
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-box-join-subtitles-package/field-notes.md:17 names measure.visual
- uses [media.concat](../op/media.concat.md) (`op:media.concat`): skills/render-box-join-subtitles-package/field-notes.md:10 names media.concat
- uses [media.join](../op/media.join.md) (`op:media.join`): skills/render-box-join-subtitles-package/SKILL.md:3 names media.join
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-box-join-subtitles-package/SKILL.md:39 names media.probe
- uses [media.transcode](../op/media.transcode.md) (`op:media.transcode`): skills/render-box-join-subtitles-package/SKILL.md:49 names media.transcode
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-box-join-subtitles-package/SKILL.md:3 names media.verify
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-join-subtitles-package/SKILL.md:33 names sandbox.run
- uses [video.transition](../op/video.transition.md) (`op:video.transition`): skills/render-box-join-subtitles-package/SKILL.md:27 names video.transition
- uses [dash](../tool/dash.md) (`tool:dash`): skills/render-box-join-subtitles-package/recipes.md:28 names dash
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-join-subtitles-package/field-notes.md:7 names ffmpeg
- uses [mediainfo](../tool/mediainfo.md) (`tool:mediainfo`): skills/render-box-join-subtitles-package/SKILL.md:64 names mediainfo
- uses [mlt](../tool/mlt.md) (`tool:mlt`): skills/render-box-join-subtitles-package/SKILL.md:85 names mlt
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-join-subtitles-package/field-notes.md:10 names numpy
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): skills/render-box-join-subtitles-package/field-notes.md:10 names OpenCV
- uses [pysubs2](../tool/pysubs2.md) (`tool:pysubs2`): skills/render-box-join-subtitles-package/SKILL.md:85 names pysubs2
- uses [shaka-packager](../tool/shaka-packager.md) (`tool:shaka-packager`): skills/render-box-join-subtitles-package/SKILL.md:85 names shaka-packager
- uses [whisper.cpp](../tool/whisper-cpp.md) (`tool:whisper-cpp`): skills/render-box-join-subtitles-package/SKILL.md:73 names whisper.cpp
