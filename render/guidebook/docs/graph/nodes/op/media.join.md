# media.join

Render Box operation · `op:media.join`

Joins 2 to 64 inputs in order into out/join.<container> (default mp4).

- Source: ops.py (OPS['media.join'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: combine audio and video, join media, media.join, 音画合成

## Guidance

Joins 2 to 64 inputs in order into out/join.<container> (default mp4). Parts that share codecs and sizes join by stream copy in seconds; set reencode to fit mixed parts into width x height (default 1080x1920, letterboxed) at fps (default 30) with 48 kHz stereo; every re-encoded part needs audio. Use it to put back together pieces rendered at the same time: separate calls, or a batch's items/<i>/ outputs. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg concat demuxer](https://ffmpeg.org/ffmpeg-formats.html#concat) · Reviewed 2026-12-12 · media.join copies packets from compatible inputs. Set reencode with target dimensions and fps for mismatched parts that all contain audio.
  **Limit** · Stream types, codecs and time bases constrain packet copying. Re-encoding requires an audio track in every part. Check timestamps and seams after joining.
