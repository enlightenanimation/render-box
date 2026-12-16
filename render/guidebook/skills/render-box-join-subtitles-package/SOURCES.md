# Sources: render-box-join-subtitles-package

Every sentence and every line of code in this skill was written for it; nothing below was copied.

- This engine's own op table (`ops.py`), the join and transcribe verbs (`worker/tool_run.py`), the verify and probe builders (`worker/ops_tools.py`) and the CPU `ffmpeg.run` allowlist (`worker/ops_gpu.py`): parameter names and ranges, the stream-copy rule, the re-encode defaults, the allowed subtitle codecs and filters.
- `docs/ml-models.md`, supporting tools: pysubs2 1.9.1, Shaka Packager 3.9.3, MediaInfo 26.10; `images/open/wave2/cli_tools.sh`: the packager and MediaInfo build checks the recipe copies.
- `skills/render-box/SKILL.md`, section 5: the default codecs and the H.264 rule.
- FFmpeg documentation, https://ffmpeg.org/ffmpeg.html and https://ffmpeg.org/ffmpeg-formats.html, licence unstated (facts only): `-map`, stream copy, the concat demuxer, `mov_text`, `webvtt`, subtitle streams in MP4, MKV and WebM.
- Shaka Packager, https://github.com/shaka-project/shaka-packager, BSD-3-Clause: `in=...,stream=...,output=...`, `--mpd_output`, `--hls_master_playlist_output`.
- pysubs2, https://github.com/tkarabela/pysubs2, MIT: loading and saving subtitle files, timing as milliseconds.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.

- **kajisho5/ffmpeg-skill SKILL.md (MIT, 16,411 stars)**, https://github.com/kajisho5/ffmpeg-skill: notes in `field-notes.md`.
- **amiaopensource/ffmprovisr (CC BY 4.0)**, https://github.com/amiaopensource/ffmprovisr: notes in `field-notes.md`.
- **the FFmpeg wiki: Xfade and FancyFilteringExamples (wiki text; cite, do not paste)**: notes in `field-notes.md`.
