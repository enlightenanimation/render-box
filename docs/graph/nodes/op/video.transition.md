# video.transition

Render Box operation · `op:video.transition`

Joins 2 to 16 clips into one video with a transition over each cut, out/output.mp4, and writes out/transition.json: when each transition starts in the joined film and the film's length.

- Source: ops.py (OPS['video.transition'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: crossfade, dissolve, slide transition, video.transition, wipe, xfade, 转场

## Guidance

Joins 2 to 16 clips into one video with a transition over each cut, out/output.mp4, and writes out/transition.json: when each transition starts in the joined film and the film's length. clips names the videos in order. transition is one name for every cut (default fade): fade, fadeblack and fadewhite (through black or white), dissolve, wipeleft, wiperight, wipeup, wipedown, slideleft, slideright, slideup, slidedown, smoothleft, smoothright, circleopen, circleclose, radial, pixelize; or transitions lists one name a cut. duration is each transition's length in seconds (default 0.5). A transition overlaps its two clips, so the film is shorter than its clips by duration a cut, and a clip no longer than the transitions on its sides is refused: plan the picture and the narration on the times in transition.json, not on the clips' sum. Every clip is scaled to fit width x height (default: the first clip's, even) with black bars and made fps (default 30); the sound crossfades over the same time, and a clip with no sound is silent. Trim clips first with media.concat or ffmpeg.run. crf defaults to 18 for H.264; an image without libx264 writes out/output.webm in VP9. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for joining clips with transitions over cuts. Not for plain joins at in/out points: use media.concat.

## Choice

- Best for: joining clips with transitions over cuts
- Not for: plain joins at in/out points
- Instead: `media.concat`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per output_second (estimate)
- Limits: Joins 2 to 16 clips into one video with a transition over each cut, out/output; A transition overlaps its two clips, so the film is shorter than its clips by duration a cut, and a clip no longer than the transitions on i; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['video.transition'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a 1080p libx264 medium encode behind one xfade
- Evidence (limits, row): ops.py OPS['video.transition'] params and guidance
- Evidence (instead, row): ops.py OPS['media.concat'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg xfade filter](https://ffmpeg.org/ffmpeg-filters.html#xfade) · Reviewed 2026-12-13 · video.transition chains one xfade and one acrossfade a cut after making every clip one size, rate, pixel format and timebase. transition.json gives each cut's start.
  **Limit** · xfade needs both inputs in one form and a known offset, so each clip's stated length must be right. The film is shorter than its clips by the duration of each cut.
