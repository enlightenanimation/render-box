# media.verify

Render Box operation · `op:media.verify`

Probes the file and attempts a full decode of its first video and first audio streams, when present.

- Source: ops.py (OPS['media.verify'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: check media format, media.verify, verify delivery, 交付规格检查

## Guidance

Probes the file and attempts a full decode of its first video and first audio streams, when present. Seeks at the start, middle and end on the first video stream. Records the entire file's sha256 and size. Use media.probe to list tracks. Check additional tracks separately if they are required for delivery. Optional expectations (width, height, fps, duration_s with duration_tolerance_s, audio required/optional/silent, video_codec, container) become pass/fail checks in out/verify.json; the call succeeds and passed is the verdict. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row media.verify: writes out/verify.json

## Linked from

- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg decoding and stream selection](https://ffmpeg.org/ffmpeg.html) · Reviewed 2026-12-12 · media.verify — Check the actual pass field after the decode and duration, dimensions or codec checks. Report completion can include a failed check.
  **Limit** · The worker exercises the first video and audio streams, where present. Check alternate tracks independently.
