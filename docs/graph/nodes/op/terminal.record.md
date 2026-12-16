# terminal.record

Render Box operation · `op:terminal.record`

Records a terminal session from a VHS tape with charmbracelet/vhs 2.0.0 (MIT) behind ttyd 1.7.4 (MIT), shown in the image's Chrome and encoded with FFmpeg.

- Source: ops.py (OPS['terminal.record'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: CLI demo GIF, terminal recording, terminal.record, 终端录屏

## Guidance

Records a terminal session from a VHS tape with charmbracelet/vhs 2.0.0 (MIT) behind ttyd 1.7.4 (MIT), shown in the image's Chrome and encoded with FFmpeg. tape is one .tape file: Set lines (FontSize, Width, Height, Theme, TypingSpeed, Padding, Framerate), Type "...", Enter, keys (Backspace, Tab, Up, Down, Ctrl+C), Sleep 1s, Hide and Show, Wait. The commands it types run in a real bash in the worker's sandbox with no internet; files are the scripts or data it reads, by the same relative names. The worker owns the output: the tape's Output lines are dropped, Source and Screenshot lines are refused, and format mp4 (default), gif or webm writes out/terminal.<format>; out/terminal.json gives frames, size and seconds. Best for CLI demos, README GIFs and tutorial clips of a command line. Not for a designed motion title: build a page and use web.capture. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. Best for recorded terminal sessions from a tape script. Not for recording a web page: use web.capture.

## Choice

- Best for: recorded terminal sessions from a tape script
- Not for: recording a web page
- Instead: `web.capture`
- Costs: cpu on cpu, start 45.0 s, 15 s per call (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['terminal.record'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['terminal.record'] params and guidance
- Evidence (instead, row): ops.py OPS['web.capture'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): ops.py row terminal.record: its guidance names Chrome
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row terminal.record: its guidance names ffmpeg
- uses [ttyd](../tool/ttyd.md) (`tool:ttyd`): ops.py row terminal.record: its guidance names ttyd
- uses [vhs](../tool/vhs.md) (`tool:vhs`): ops.py row terminal.record: its guidance names vhs

## Linked from

- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [vhs](../tool/vhs.md) (`tool:vhs`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [VHS README](https://github.com/charmbracelet/vhs) · Reviewed 2026-12-14 · terminal.record: tapes as code: Output, Set, Type, Enter, Sleep; needs ffmpeg and ttyd; MIT
  **Limit** · The tape's Output lines are dropped and Source and Screenshot lines are refused; the worker owns the output names.
- [The terminal has fewer columns than v0.12.1 at font size 20](https://github.com/charmbracelet/vhs/issues/813) · Reviewed 2026-12-14 · terminal.record: 65 against 71 columns at FontSize 20, Width 1000; some font sizes match
  **Limit** · The tape's Output lines are dropped and Source and Screenshot lines are refused; the worker owns the output names.
- [Nerd Font icons are blank or wrong with the default font list](https://github.com/charmbracelet/vhs/issues/820) · Reviewed 2026-12-14 · terminal.record: private-use icon glyphs blank or wrong with the default FontFamily
  **Limit** · The tape's Output lines are dropped and Source and Screenshot lines are refused; the worker owns the output names.
