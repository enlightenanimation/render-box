# media.probe

Render Box operation · `op:media.probe`

ffprobe's JSON of each input named in files (format, streams, chapters: duration, codecs, sizes, frame rates, rotation) in out/probe.json, keyed by input name.

- Source: ops.py (OPS['media.probe'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: inspect streams, media metadata, media.probe, 媒体流信息

## Guidance

ffprobe's JSON of each input named in files (format, streams, chapters: duration, codecs, sizes, frame rates, rotation) in out/probe.json, keyed by input name. Cheap: read it before you cut or encode. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for stream facts before you cut or encode. Not for a full decode check: use media.verify.

## Choice

- Best for: stream facts before you cut or encode
- Not for: a full decode check
- Instead: `media.verify`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['media.probe'] guidance
- Evidence (costs, estimate): design estimate: one ffprobe read per file, about a second each
- Evidence (limits, row): ops.py OPS['media.probe'] params and guidance
- Evidence (instead, row): ops.py OPS['media.verify'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row media.probe: writes out/probe.json
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row media.probe: its guidance names ffprobe

## Linked from

- [render-box-architecture-and-interior-walkthrough](../skill/render-box-architecture-and-interior-walkthrough.md) (`skill:render-box-architecture-and-interior-walkthrough`) uses this
- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-broll-and-plates](../skill/render-box-broll-and-plates.md) (`skill:render-box-broll-and-plates`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-documents-diagrams](../skill/render-box-documents-diagrams.md) (`skill:render-box-documents-diagrams`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-generators](../skill/render-box-generators.md) (`skill:render-box-generators`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-map-story-and-terrain-flythrough](../skill/render-box-map-story-and-terrain-flythrough.md) (`skill:render-box-map-story-and-terrain-flythrough`) uses this
- [render-box-molecular-and-cellular-animation](../skill/render-box-molecular-and-cellular-animation.md) (`skill:render-box-molecular-and-cellular-animation`) uses this
- [render-box-museum-object-study](../skill/render-box-museum-object-study.md) (`skill:render-box-museum-object-study`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-physics-experiment-explainer](../skill/render-box-physics-experiment-explainer.md) (`skill:render-box-physics-experiment-explainer`) uses this
- [render-box-scientific-dataset-visualization](../skill/render-box-scientific-dataset-visualization.md) (`skill:render-box-scientific-dataset-visualization`) uses this
- [render-box-screen-or-sign-replacement](../skill/render-box-screen-or-sign-replacement.md) (`skill:render-box-screen-or-sign-replacement`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-shots-from-storyboard](../skill/render-box-shots-from-storyboard.md) (`skill:render-box-shots-from-storyboard`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-box-worlds](../skill/render-box-worlds.md) (`skill:render-box-worlds`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-brief](../skill/render-studio-brief.md) (`skill:render-studio-brief`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [render-studio-script](../skill/render-studio-script.md) (`skill:render-studio-script`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ffprobe stream and chapter inspection](https://ffmpeg.org/ffprobe.html) · Reviewed 2026-12-12 · media.probe — Inspect format, streams and chapters for each named input before choosing a transformation.
  **Limit** · A valid header cannot establish decodability through the entire file. Check the intended streams and duration.
