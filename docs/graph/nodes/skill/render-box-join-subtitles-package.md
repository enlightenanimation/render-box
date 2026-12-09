# render-box-join-subtitles-package

Render Box skill · `skill:render-box-join-subtitles-package`

Join rendered parts into one file with media.join (stream copy or re-encode), attach subtitles as a separate track with ffmpeg.run and audio.transcribe, verify the result with media.verify, and package it for streaming with Shaka Packager. Load it when pieces rendered apart must become one deliverable.

- Source: skills/render-box-join-subtitles-package/SKILL.md

## Links

- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-box-join-subtitles-package/SKILL.md:3 names audio.transcribe
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-join-subtitles-package/SKILL.md:3 names ffmpeg.run
- uses [media.join](../op/media.join.md) (`op:media.join`): skills/render-box-join-subtitles-package/SKILL.md:3 names media.join
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-box-join-subtitles-package/SKILL.md:33 names media.probe
- uses [media.transcode](../op/media.transcode.md) (`op:media.transcode`): skills/render-box-join-subtitles-package/SKILL.md:43 names media.transcode
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-box-join-subtitles-package/SKILL.md:3 names media.verify
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-join-subtitles-package/SKILL.md:27 names sandbox.run
- uses [mediainfo](../tool/mediainfo.md) (`tool:mediainfo`): skills/render-box-join-subtitles-package/SKILL.md:58 names mediainfo
- uses [whisper.cpp](../tool/whisper-cpp.md) (`tool:whisper-cpp`): skills/render-box-join-subtitles-package/SKILL.md:67 names whisper.cpp
