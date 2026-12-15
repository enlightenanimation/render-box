# measure.cuts

Render Box operation · `op:measure.cuts`

Checks a video's hard cuts against its planned cut list: cuts lists the planned cut times in seconds (none for one continuous shot).

- Source: ops.py (OPS['measure.cuts'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: edit timing, measure.cuts, shot boundaries, 镜头切点检测

## Guidance

Checks a video's hard cuts against its planned cut list: cuts lists the planned cut times in seconds (none for one continuous shot). The picture is decoded to small grey frames; a frame whose mean absolute difference from the one before reaches threshold (default 0.25, 0 to 1) and peaks there is a cut, and so is a smaller peak of at least 0.03 that is five times the change of the frames around it (two shots of like brightness). A change that comes back to the earlier picture within two frames is a flash and counts as a spurious cut. Blockers: the picture changes at all; every planned cut found within tolerance_frames (default 2); no spurious cut. A warning: the mean offset over half the tolerance. Dissolves are not detected, so a plan lists hard cuts only. Writes out/metrics.json with each missed and spurious cut's time and frame and a score from 0 to 1. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for hard cuts against a planned cut list. Not for file probing: use media.probe.

## Choice

- Best for: hard cuts against a planned cut list
- Not for: file probing
- Instead: `media.probe`
- Costs: cpu on cpu, start 45.0 s, 0.2 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['measure.cuts'] guidance
- Evidence (costs, estimate): design estimate: FFmpeg decodes to 64x36 grey, then one pass of frame differences
- Evidence (limits, row): ops.py OPS['measure.cuts'] params and guidance
- Evidence (instead, row): ops.py OPS['media.probe'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.cuts: writes out/metrics.json

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-natural-talking-head](../skill/render-box-natural-talking-head.md) (`skill:render-box-natural-talking-head`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-box-worlds](../skill/render-box-worlds.md) (`skill:render-box-worlds`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-pipeline-hand-drawn-2d](../skill/render-pipeline-hand-drawn-2d.md) (`skill:render-pipeline-hand-drawn-2d`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animatic](../skill/render-studio-animatic.md) (`skill:render-studio-animatic`) uses this
- [render-studio-brief](../skill/render-studio-brief.md) (`skill:render-studio-brief`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this
- [render-studio-layout](../skill/render-studio-layout.md) (`skill:render-studio-layout`) uses this
- [render-studio-shot-cards](../skill/render-studio-shot-cards.md) (`skill:render-studio-shot-cards`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Wedge title sequence](../style/constructivist-poster--wedge-title-sequence.md) (`style:constructivist-poster/wedge-title-sequence`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [PySceneDetect detector documentation](https://www.scenedetect.com/docs/latest/api/detectors.html) · Reviewed 2026-12-12 · measure.cuts compares successive grayscale frames with a fixed threshold and checks peaks against planned hard cuts. An independent PySceneDetect run can provide an adaptive baseline.
  **Limit** · PySceneDetect is a separate comparator. Record its color features, window and scene-length rule, use a common matching tolerance and tune on other clips. Count false detections during flashes and pans.
- [TransNet V2 paper](https://arxiv.org/abs/2008.04838) · Reviewed 2026-12-12 · For measure.cuts, this paper gives a learned shot transition method for a possible external comparison.
  **Limit** · A shot transition can span several frames. Freeze a hard-cut labeling rule and check model rights and resource limits before any trial.
