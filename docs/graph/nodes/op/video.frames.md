# video.frames

Render Box operation · `op:video.frames`

Samples frames from a video: every_s seconds, count frames spread evenly, or one frame at each second in times, in the order given (at most 120), as out/frame_NNNN.<png|jpeg>, optionally scaled to width; sheet adds out/sheet.<format>, a...

- Source: ops.py (OPS['video.frames'])
- Status: offered
- State: files
- Operation version 2
- Eligible workers in preference order · cpu
- Also called: extract frames, frame sampling, video.frames, 提取视频帧, 视频抽帧

## Guidance

Samples frames from a video: every_s seconds, count frames spread evenly, or one frame at each second in times, in the order given (at most 120), as out/frame_NNNN.<png|jpeg>, optionally scaled to width; sheet adds out/sheet.<format>, a contact sheet of them in columns. A time at or past the video's end fails the call by name. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for sampling frames or a sheet from a video. Not for file facts: use media.probe.

## Choice

- Best for: sampling frames or a sheet from a video
- Not for: file facts
- Instead: `media.probe`
- Costs: cpu on cpu, start 45.0 s, 0.2 s per frame (estimate)
- Limits: every_s seconds, count frames spread evenly, or one frame at each second in times, in the order given (at most 120), as out/frame_NNNN; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['video.frames'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['video.frames'] params and guidance
- Evidence (instead, row): ops.py OPS['media.probe'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [Direct a code-built motion film by beats and gate it on measured frames](../method/direct-code-motion-film-with-frame-measured-gates.md) (`method:direct-code-motion-film-with-frame-measured-gates`) uses this
- [Replace a banned object with the wanted camera move](../method/replace-a-banned-object-with-the-wanted-camera-move.md) (`method:replace-a-banned-object-with-the-wanted-camera-move`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-broll-and-plates](../skill/render-box-broll-and-plates.md) (`skill:render-box-broll-and-plates`) uses this
- [render-box-character-sheet-from-references](../skill/render-box-character-sheet-from-references.md) (`skill:render-box-character-sheet-from-references`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-game-vfx-and-particle-effect](../skill/render-box-game-vfx-and-particle-effect.md) (`skill:render-box-game-vfx-and-particle-effect`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-read-text](../skill/render-box-read-text.md) (`skill:render-box-read-text`) uses this
- [render-box-screen-or-sign-replacement](../skill/render-box-screen-or-sign-replacement.md) (`skill:render-box-screen-or-sign-replacement`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-shots-from-storyboard](../skill/render-box-shots-from-storyboard.md) (`skill:render-box-shots-from-storyboard`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-box-worlds](../skill/render-box-worlds.md) (`skill:render-box-worlds`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-animatic](../skill/render-studio-animatic.md) (`skill:render-studio-animatic`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this
- [render-studio-frames-are-film](../skill/render-studio-frames-are-film.md) (`skill:render-studio-frames-are-film`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Datamosh](../style/glitch-crt-and-y2k-screen--datamosh.md) (`style:glitch-crt-and-y2k-screen/datamosh`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Footage turned to painting](../style/painted-watercolour-and-matte--footage-turned-to-painting.md) (`style:painted-watercolour-and-matte/footage-turned-to-painting`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg sampling and seeking](https://ffmpeg.org/ffmpeg.html#Main-options) · Reviewed 2026-12-12 · video.frames — Choose explicit source times, an interval or an evenly distributed count. Use a sheet to compare framing.
  **Limit** · A sparse sheet cannot prove continuity or exact boundaries. Decode the relevant interval if a cut matters.
