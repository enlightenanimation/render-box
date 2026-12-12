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

ffprobe's JSON of each input named in files (format, streams, chapters: duration, codecs, sizes, frame rates, rotation) in out/probe.json, keyed by input name. Cheap: read it before you cut or encode. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row media.probe: writes out/probe.json
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row media.probe: its guidance names ffprobe

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-documents-diagrams](../skill/render-box-documents-diagrams.md) (`skill:render-box-documents-diagrams`) uses this
- [render-box-generators](../skill/render-box-generators.md) (`skill:render-box-generators`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [render-studio-script](../skill/render-studio-script.md) (`skill:render-studio-script`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ffprobe stream and chapter inspection](https://ffmpeg.org/ffprobe.html) · Reviewed 2026-12-12 · media.probe — Inspect format, streams and chapters for each named input before choosing a transformation.
  **Limit** · A valid header cannot establish decodability through the entire file. Check the intended streams and duration.
