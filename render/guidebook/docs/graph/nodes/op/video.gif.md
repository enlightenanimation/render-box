# video.gif

Render Box operation · `op:video.gif`

A GIF with its own palette: the palette is made from the whole clip (colors, default 256) and then used, in one call; or palette names a staged .png palette (one FFmpeg palettegen wrote, or image.palette_lut's colours) so several GIFs...

- Source: ops.py (OPS['video.gif'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.gif, 动图导出

## Guidance

A GIF with its own palette: the palette is made from the whole clip (colors, default 256) and then used, in one call; or palette names a staged .png palette (one FFmpeg palettegen wrote, or image.palette_lut's colours) so several GIFs share exact colours. fps (default 15), width (height follows), dither (default sierra2_4a; none keeps flat colour flat, bayer is the ordered pattern), loop (0 forever, -1 once). Writes out/anim.gif. max_kb (8 to 20000) is a platform's file-size limit in KB (1024 bytes): the GIF is then passed to gifsicle (Eddie Kohler, GPL-2.0, run as its own program), which tries, in order, its lossless -O3, lossy LZW at 20, 40, 80, 120 and 200, and 128, 64 and 32 colours at lossy 200, and keeps the first under the limit with every frame and its timing (the frame count is checked). out/gif.json gives bytes_before, bytes, frames, the step kept and every step tried. When no step fits, the call fails and names the smallest size reached: lower fps or width, or shorten the loop. Best for animated stickers, emoji and banners that must stay under a platform's limit. Not for a sticker platform that wants WebP or WebM, not GIF: use media.transcode. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for GIFs with their own palette. Not for other codecs: use media.transcode.

## Choice

- Best for: GIFs with their own palette
- Not for: other codecs
- Instead: `media.transcode`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['video.gif'] guidance
- Evidence (costs, estimate): design estimate, not a live call: two passes over a short clip
- Evidence (limits, row): ops.py OPS['video.gif'] params and guidance
- Evidence (instead, row): ops.py OPS['media.transcode'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row video.gif: its guidance names ffmpeg
- uses [gifsicle](../tool/gifsicle.md) (`tool:gifsicle`): ops.py row video.gif: its guidance names gifsicle

## Linked from

- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Wiggle stereo](../style/stereo-anaglyph-3d--wiggle-stereo.md) (`style:stereo-anaglyph-3d/wiggle-stereo`) uses this
- [gifsicle](../tool/gifsicle.md) (`tool:gifsicle`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg palettegen filter](https://ffmpeg.org/ffmpeg-filters.html#palettegen) · Reviewed 2026-12-13 · video.gif builds one palette for the clip with palettegen and maps every frame to it with paletteuse and the chosen dither.
  **Limit** · A GIF holds at most 256 colours and one-bit transparency. Long or wide clips grow large quickly, and a named palette is used as given.
