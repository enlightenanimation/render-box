# media.concat

Render Box operation · `op:media.concat`

Cuts and joins clips into one video, out/output.mp4: each clip is {input, in_s, out_s} (seconds; out_s absent runs to the clip's end), scaled only down and padded with black to width x height (default 1080x1920, even), optional fps, its...

- Source: ops.py (OPS['media.concat'])
- Status: offered
- State: files
- Operation version 2
- Eligible workers in preference order · cpu
- Also called: concatenate clips, media.concat, stitch footage, 拼接视频

## Guidance

Cuts and joins clips into one video, out/output.mp4: each clip is {input, in_s, out_s} (seconds; out_s absent runs to the clip's end), scaled only down and padded with black to width x height (default 1080x1920, even), optional fps, its audio made stereo (silence for a clip with none). A clip's caption and cta are drawn in white on a dark box near the bottom, the cta lowest and largest; a line feed starts a new line. crf defaults to 18 for H.264 and 32 for VP9; the sound is AAC at 44.1 kHz or Opus at 48 kHz, 96 kbit/s. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for cutting and joining clips at in/out points. Not for transitions over cuts: use video.transition.

## Choice

- Best for: cutting and joining clips at in/out points
- Not for: transitions over cuts
- Instead: `video.transition`
- Costs: cpu on cpu, start 45.0 s, 0.4 s per output_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['media.concat'] guidance
- Evidence (costs, estimate): design estimate: a 1080x1920 libx264 medium encode at crf 18 on 16 vCPU
- Evidence (limits, row): ops.py OPS['media.concat'] params and guidance
- Evidence (instead, row): ops.py OPS['video.transition'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [Stitch stills, dialogue, music and video into one sequence](../method/stitch-stills-dialogue-music-and-video-into-one-sequence.md) (`method:stitch-stills-dialogue-music-and-video-into-one-sequence`) alternative to this
- [GL Transitions](../repo/gl-transitions--gl-transitions.md) (`repo:gl-transitions/gl-transitions`) uses this
- [render-box-app-and-website-demo](../skill/render-box-app-and-website-demo.md) (`skill:render-box-app-and-website-demo`) uses this
- [render-box-data-and-documentary-story](../skill/render-box-data-and-documentary-story.md) (`skill:render-box-data-and-documentary-story`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-box-worlds](../skill/render-box-worlds.md) (`skill:render-box-worlds`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animatic](../skill/render-studio-animatic.md) (`skill:render-studio-animatic`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this
- [render-studio-frames-are-film](../skill/render-studio-frames-are-film.md) (`skill:render-studio-frames-are-film`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg concat filter](https://ffmpeg.org/ffmpeg-filters.html#concat) · Reviewed 2026-12-12 · media.concat combines ordered clip ranges on one canvas. Inspect the output cadence, audio sample rate and stereo layout.
  **Limit** · The worker can add silence for a clip with a known duration and no audio track. Converting sample rate and layout does not normalize loudness.
