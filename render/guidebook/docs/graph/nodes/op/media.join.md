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

Joins 2 to 64 inputs in order into out/join.<container> (default mp4). Parts that share codecs and sizes join by stream copy in seconds; set reencode to fit mixed parts into width x height (default 1080x1920, letterboxed) at fps (default 30) with 48 kHz stereo; every re-encoded part needs audio. Use it to put back together pieces rendered at the same time: separate calls, or a batch's items/<i>/ outputs. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for joining whole files, by stream copy when they match. Not for trimming parts: use media.concat.

## Choice

- Best for: joining whole files, by stream copy when they match
- Not for: trimming parts
- Instead: `media.concat`
- Costs: cpu on cpu, start 45.0 s, 0.3 s per input_second (estimate)
- Limits: Joins 2 to 64 inputs in order into out/join; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['media.join'] guidance
- Evidence (costs, estimate): design estimate: a stream copy is near free; a 1080p libx264 re-encode about 0.5 s an input second on 16 vCPU
- Evidence (limits, row): ops.py OPS['media.join'] params and guidance
- Evidence (instead, row): ops.py OPS['media.concat'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`) uses this
- [Minimal tech keynote](../style/high-key-studio-white--minimal-tech-keynote.md) (`style:high-key-studio-white/minimal-tech-keynote`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg concat demuxer](https://ffmpeg.org/ffmpeg-formats.html#concat) · Reviewed 2026-12-12 · media.join copies packets from compatible inputs. Set reencode with target dimensions and fps for mismatched parts that all contain audio.
  **Limit** · Stream types, codecs and time bases constrain packet copying. Re-encoding requires an audio track in every part. Check timestamps and seams after joining.
