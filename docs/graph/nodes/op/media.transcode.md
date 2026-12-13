# media.transcode

Render Box operation · `op:media.transcode`

Full-file transcoding on CPU with the image's FFmpeg: H.264, HEVC, VP9, AV1, ProRes or GIF, each where the image has its encoder; AAC, Opus, MP3, FLAC, PCM, Vorbis; optional scale (width or height, aspect kept), fps, CRF, speed,...

- Source: ops.py (OPS['media.transcode'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: change codec, media.transcode, video conversion, 视频转码

## Guidance

Full-file transcoding on CPU with the image's FFmpeg: H.264, HEVC, VP9, AV1, ProRes or GIF, each where the image has its encoder; AAC, Opus, MP3, FLAC, PCM, Vorbis; optional scale (width or height, aspect kept), fps, CRF, speed, bitrates, trim. One output, out/output.<container>. To compare encodes (codecs, CRF, sizes) or transcode many files, send one call with items, one params overlay each. Video codecs here: H.264 (x264), HEVC (x265), VP9, AV1 (SVT-AV1), ProRes, GIF. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row media.transcode: its guidance names ffmpeg

## Linked from

- [render-box](../skill/render-box.md) (`skill:render-box`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-generators](../skill/render-box-generators.md) (`skill:render-box-generators`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-studio-brief](../skill/render-studio-brief.md) (`skill:render-studio-brief`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg stream copying and transcoding](https://ffmpeg.org/ffmpeg.html#Streamcopy) · Reviewed 2026-12-12 · media.transcode can copy a compatible stream without decoding and encoding it. Select a video codec instead of copy to change image size or frame rate.
  **Limit** · Container and codec combinations depend on the engine. Verify the output streams and timestamps. A successful remux alone says nothing about the quality of a separate encode.
- [Structural similarity index by Wang and colleagues](https://www.cns.nyu.edu/~lcv/ssim/) · Reviewed 2026-12-12 · For media.transcode, pin luma conversion, dynamic range, window and scale before comparing frame pairs at matched delivery bitrate.
  **Limit** · A frame average can conceal dropped frames, brief corruption and temporal flicker. Check timeline alignment and inspect worst frames.
