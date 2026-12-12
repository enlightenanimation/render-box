# audio.line_check

Render Box operation · `op:audio.line_check`

Checks a rendered line: it is heard back with whisper.cpp (the image's transcriber) and scored against its script.

- Source: ops.py (OPS['audio.line_check'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.line_check, check spoken words, dialogue accuracy, 台词校对

## Guidance

Checks a rendered line: it is heard back with whisper.cpp (the image's transcriber) and scored against its script. audio is the take, a mix or a video (its first audio stream; offset_s and length_s pick the line's window in a longer file). script is the line's studio.direction.v1 .json (or a studio.timeline.v1 whose voice clips carry lines), line its id when the script holds more than one. Blockers: wer, the word error rate after case and punctuation are dropped, at most max_wer (default 0.1); onset, given plan (audio.direct's out/plan.json), the 90th percentile of each heard word's onset error against its planned onset, at most max_onset_frames (default 3) at fps (the script's, default 24); and slot, given a plan and a line with slot_s, the take's length within a frame of its slot. Without a plan the onset lane is not_applicable. Writes out/check.json (the heard words with their times, each word's error) and out/metrics.json. whisper.cpp's word times are good to about 50 ms, so a frame or two of error is the reader's; the limits are starting points to calibrate on live renders. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.line_check: writes out/check.json
- uses [whisper.cpp](../tool/whisper-cpp.md) (`tool:whisper-cpp`): ops.py row audio.line_check: its guidance names whisper.cpp

## Linked from

- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Whisper recognition limits](https://arxiv.org/pdf/2212.04356) · Reviewed 2026-12-12 · audio.line_check — Whisper can produce words unrelated to an input. Use the heard transcript to flag substitutions or omissions and inspect suspect audio directly.
  **Limit** · The local wrapper uses whisper.cpp. Estimate onset error only with a plan. Recognition timing uncertainty can span multiple frames. A word score cannot establish speaker likeness.
