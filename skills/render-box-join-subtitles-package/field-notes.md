# Field notes for render-box-join-subtitles-package

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### kajisho5/ffmpeg-skill SKILL.md (MIT, 16,411 stars)

A complete agent skill for FFmpeg editing; what it adds to ours is its working rules, not commands.
- **One ordinary edit is one call**: for a cut, resize, pad, rotation, speed, format or sound change, do not probe, dry-run, re-probe and check; the writing tool reads its input, refuses what it cannot do and verifies what it wrote. Probing first is for deliveries of three or more steps, long jobs, and edits that change what the picture shows (text, graphics, subject crop, colour, transition).
- Plan from real numbers (a probe), never assumed sizes or rates. Report from the tool's own document (what was written, its length, any miss against the request).
- Its tool list is a checklist of what an editing surface needs: probe, check, sync, multicam, scenes, cropdetect, report, silence, loudness, stabilize, overlay, metadata, cut, render, batch, verify. Ours covers probe (`media.probe`), verify (`media.verify`), cut and join (`media.concat`, `media.join`), loudness (`audio.process`), scenes (`measure.cuts`); **gaps**: silence goes through `ffmpeg.run` (`silencedetect` is allowed); `cropdetect` and the vid.stab filters are in the worker's refused GPL list, so crop detection and stabilising are `sandbox.run` scripts (edge statistics in NumPy; PyPI `vidstab` needs OpenCV, not checked as present); sync has no op.
Agent loop: **look up** (skip it for a one-call edit) and **judge** (the tool verifies its own output).
Does not transfer: its scripts (we call ops); hardware encoders.

### amiaopensource/ffmprovisr (CC BY 4.0)

About 100 explained command lines; each names every flag. Useful sections for us: stream mapping and filtergraph basics; pillarbox and letterbox; change display aspect ratio without re-encoding; fade both streams; crop; deinterlace and inverse telecine; watermark and burnt-in timecode; image sequence to video; split and join; one-pass and two-pass loudness; vectorscope, waveform and out-of-broadcast-range views (a **judge** picture for grade work); frame checksums (`framemd5`) to prove two encodes hold the same pictures.
- `framemd5` is the cheap replay proof for a video result (same hashes, same frames), but it is not among `ffmpeg.run`'s output formats: hash decoded frames in `sandbox.run`, or use `measure.replay` and `measure.visual`.
Agent loop: **look up**. Does not transfer: any line with `libx264`, `libx265` or another GPL encoder or filter: `ffmpeg.run`'s allowlist refuses them; encode through `media.transcode`.

### the FFmpeg wiki: Xfade and FancyFilteringExamples (wiki text; cite, do not paste)

- `xfade` joins two clips with a named transition; `offset` = first clip's length − transition `duration`, and both inputs must share size, pixel format, frame rate and timebase (scale, `fps` and `settb` first). Chain for more clips with each offset = running length so far − duration. A `custom` transition takes an expression (`expr`), so a new wipe is a formula, not a new tool.
- FFmpeg's source filters (`cellauto`, `life`, `mandelbrot`, `gradients`) are **not in the worker's allowlist**: make those plates with `glsl.render` instead. The wiki page stays useful only as a list of ideas.
Agent loop: **write source**.
