---
name: render-box-join-subtitles-package
description: Join rendered parts into one file with media.join (stream copy or re-encode), attach subtitles as a separate track with ffmpeg.run and audio.transcribe, verify the result with media.verify, and package it for streaming with Shaka Packager. Load it when pieces rendered apart must become one deliverable.
---

# Join, subtitle and package on Render Box

Read `render-box` first for the call flow. This is the last mile: pieces that were rendered apart (shots, parts of
one long capture, a batch's items) become one file that a viewer can open, with timed text beside the picture and,
when needed, the files a streaming player wants. Frames are film, not slides: subtitles travel as a track or a sidecar
file next to the picture; they are never drawn onto a frame.

## The fastest correct paths

1. **Join pieces that match.** `media.join {parts: ["a.mp4", "b.mp4", "c.mp4"]}`. By default it is a stream copy:
   it joins 2 to 64 inputs in the order you list them into `out/join.mp4` without re-encoding. That works only
   when every part has the same codecs and sizes (parts rendered by one op with one set of params do). Choose
   `container`: `mp4` (default), `mov`, `mkv` or `webm`; a copy into `webm` is refused.
2. **Join pieces that differ.** Set `reencode: true`. Every part is fitted into `width` x `height` (default
   1080x1920, letterboxed) at `fps` (default 30), with 48 kHz stereo sound. Every re-encoded part needs an audio
   stream. With `reencode: true` and no `container` the open image writes `out/join.webm` (VP9, Opus); name `container`
   yourself, or use the file name the record returns in every later step (for webm: `-c:s webvtt`, `out/final.webm`). `width`, `height` and `fps` without `reencode` are refused.
3. **Subtitles as a soft track.** Run `audio.transcribe {audio: "join.mp4", language: "en"}` on the joined file. It writes
   `out/transcript.srt`, `.vtt`, `.ass` and `out/transcript.json` (words with start and end). Then attach the
   `.srt` with `ffmpeg.run`: `["-i", "join.mp4", "-i", "transcript.srt", "-map", "0", "-map", "1", "-c", "copy",
   "-c:s", "mov_text", "out/final.mp4"]`. For `.mkv` use `-c:s srt` (or `ass`), for `.webm` use `-c:s webvtt`.
4. **Streaming files.** Shaka Packager, on the open image only, in a bash `sandbox.run`: see
   [`recipes.md`](recipes.md).

## Mistakes people make

- **Copying parts that do not match.** A stream copy of parts with different codecs, sizes or frame rates plays wrong
  or fails. When in doubt, probe each part with `media.probe` first and compare `codec_name`, `width`, `height`
  and `r_frame_rate`.
- **Subtitles from the parts, times from the whole.** Transcribe the joined file, so the times already count from
  the start of the whole. If you must reuse a part's cues, shift each by the summed lengths of the parts before it, and
  take those lengths from `media.probe` of the real parts, not from the cut list.
- **Speech text from music.** `audio.transcribe` writes lines such as `[MUSIC]` over audio with no speech. A non-blank line is
  not proof of speech: drop the bracketed lines before you ship the track.
  Audio with no speech gives an empty `transcript.srt`: check its bytes and skip the subtitle track.
- **H.264 and HEVC.** A stream copy keeps the parts' own codecs. On the open image a re-encoded join is VP9 in WebM by
  default, AV1 in `mp4` and VP9 in `mkv`, never H.264, and a `mov` re-encode is refused by name; for H.264 run
  `media.transcode {container: "mp4", video: "h264"}` on the joined file where the operator ran `enable-openh264`. HEVC is
  not offered there. On the hosted Render Box a re-encoded join is H.264 (x264) with AAC in `mp4`, `mov` or `mkv`, and VP9
  with Opus in `webm`; for HEVC run `media.transcode` on the joined file.
- **A join with no audio.** A re-encoded part with no audio stream fails the call. Give each part a silent track first: `ffmpeg.run` with `-f lavfi -i anullsrc=r=48000:cl=stereo -shortest -c:v copy`.

## How to prove it

- **The first video and audio streams.** `media.verify {file: "join.mp4", duration_s: <sum>, duration_tolerance_s: 0.1,
  width: 1080, height: 1920, fps: 30, audio: "required"}`. Read the verdict from `passed` in `out/verify.json`.
  Run a separate check for any additional tracks the delivery requires.
- **The duration.** Set `duration_s` to the sum of the parts' lengths from `media.probe`. A stream copy can differ
  from that sum at each seam, so take your tolerance from a measured join, not a guess.
- **The tracks.** `media.probe` of the final file lists a stream whose `codec_type` is `subtitle`. In `sandbox.run`
  with `/opt/tools/venv/bin/python`, `pysubs2.load("transcript.srt")` gives the cues; the last cue's end (`subs[-1].end`, in milliseconds) must not pass the
  video's duration times 1000.
- **A package.** `mediainfo --Output=JSON` on each packaged file names its container and tracks; the `.mpd` or `.m3u8` must
  list one representation per stream you packed.

## What it cannot do

- `media.join` does not blend: it cuts. For a crossfade, use `ffmpeg.run` with `xfade` and `acrossfade` (both on its filter
  list) and a re-encode.
- It does not repair broken parts. Verify each part first.
- Burning subtitles into the picture is out of scope on purpose.
- `audio.transcribe` is whisper.cpp small multilingual: check names and numbers by eye. It is not a script.
- Shaka Packager and MediaInfo are in the open image's second tool set; the image's build runs one small check of each.
  This recipe has not been run. Probe with `ls /opt/tools/bin/packager /usr/bin/mediainfo`. The hosted image has neither.

## Do not

- Do not join before you have looked at each part: one bad part makes the whole file bad.
- Do not trust the `join` call's success as proof of sync. Verify and probe the output.
- Do not run `media.join` per pair to build a long file. Send all parts in one call (2 to 64).

## Choosing and checking image components

Adjust subtitle times with `pysubs2` and check the last cue as well as the first. Drift growing over the cut usually means a frame-rate conversion. Inspect clip boundaries on an `mlt` timeline before encoding. For segmented delivery with `shaka-packager`, compare timestamps and track durations across renditions. An error that first appears at a switch points to segment alignment.
