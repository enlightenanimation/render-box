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

Full-file transcoding on CPU with the image's FFmpeg: H.264, HEVC, VP9, AV1, ProRes or GIF, each where the image has its encoder; AAC, Opus, MP3, FLAC, PCM, Vorbis; optional scale (width or height, aspect kept), fps, CRF, speed, bitrates, trim. One output, out/output.<container>. The VJ codecs, for loops a VJ program (Resolume, VDMX, TouchDesigner, MadMapper) plays from GPU textures, go in container mov: hap (DXT1, opaque), hap_alpha (DXT5, keeps the alpha channel), hap_q (YCoCg DXT5, sharper colour at about twice the size), each Snappy-compressed in 4 chunks for threaded decode, and dxv (Resolume's DXV, DXT1, opaque). A side that is not a multiple of 4 is padded, never scaled (DXV pads its width to a multiple of 16, which FFmpeg's DXV reader needs); crf and video_bitrate_k are refused for them; audio pcm or aac. Check the file with media.verify, which names the codec (hap, dxv) and its tag (Hap1, Hap5, HapY). Best for loops a VJ plays live and scrubs. Not for delivery to viewers or a platform: use h264 or vp9. To compare encodes (codecs, CRF, sizes) or transcode many files, send one call with items, one params overlay each. Video codecs here: H.264 (x264), HEVC (x265), VP9, AV1 (SVT-AV1), ProRes, GIF, HAP, DXV. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for whole-file codec, size and rate changes. Not for custom filter graphs: use ffmpeg.run.

## Choice

- Best for: whole-file codec, size and rate changes
- Not for: custom filter graphs
- Instead: `ffmpeg.run`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['media.transcode'] guidance
- Evidence (costs, estimate): design estimate for a 1080p libx264 medium encode on 16 vCPU
- Evidence (limits, row): ops.py OPS['media.transcode'] params and guidance
- Evidence (instead, row): ops.py OPS['ffmpeg.run'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row media.transcode: its guidance names ffmpeg

## Linked from

- [render-box](../skill/render-box.md) (`skill:render-box`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-broll-and-plates](../skill/render-box-broll-and-plates.md) (`skill:render-box-broll-and-plates`) uses this
- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-generators](../skill/render-box-generators.md) (`skill:render-box-generators`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-screen-or-sign-replacement](../skill/render-box-screen-or-sign-replacement.md) (`skill:render-box-screen-or-sign-replacement`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-brief](../skill/render-studio-brief.md) (`skill:render-studio-brief`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Super 8 home movie](../style/analog-film-and-archive--super-8-home-movie.md) (`style:analog-film-and-archive/super-8-home-movie`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Trailer title card](../style/anamorphic-widescreen-cinema--trailer-title-card.md) (`style:anamorphic-widescreen-cinema/trailer-title-card`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Pop-art blow-up](../style/comic-book-and-ben-day--pop-art-blow-up.md) (`style:comic-book-and-ben-day/pop-art-blow-up`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Icon and UI motion](../style/flat-vector--icon-and-ui-motion.md) (`style:flat-vector/icon-and-ui-motion`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Boiling line animation](../style/hand-drawn-sketch-and-doodle--boiling-line-animation.md) (`style:hand-drawn-sketch-and-doodle/boiling-line-animation`) uses this
- [Notebook and sticky-note doodle](../style/hand-drawn-sketch-and-doodle--notebook-and-sticky-note-doodle.md) (`style:hand-drawn-sketch-and-doodle/notebook-and-sticky-note-doodle`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Comic-print 3D (Spider-Verse look)](../style/hand-painted-3d--comic-print-3d-spider-verse-look.md) (`style:hand-painted-3d/comic-print-3d-spider-verse-look`) uses this
- [Watercolour 3D with line](../style/hand-painted-3d--watercolour-3d-with-line.md) (`style:hand-painted-3d/watercolour-3d-with-line`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Duotone](../style/limited-palette-and-noir--duotone.md) (`style:limited-palette-and-noir/duotone`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Broadcast package](../style/motion-graphics--broadcast-package.md) (`style:motion-graphics/broadcast-package`) uses this
- [Shape burst and accent pack](../style/motion-graphics--shape-burst-and-accent-pack.md) (`style:motion-graphics/shape-burst-and-accent-pack`) uses this
- [Transition pack](../style/motion-graphics--transition-pack.md) (`style:motion-graphics/transition-pack`) uses this
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`) uses this
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Footage turned to painting](../style/painted-watercolour-and-matte--footage-turned-to-painting.md) (`style:painted-watercolour-and-matte/footage-turned-to-painting`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`) uses this
- [Pixel scenery loop](../style/pixel-art--pixel-scenery-loop.md) (`style:pixel-art/pixel-scenery-loop`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg stream copying and transcoding](https://ffmpeg.org/ffmpeg.html#Streamcopy) · Reviewed 2026-12-12 · media.transcode can copy a compatible stream without decoding and encoding it. Select a video codec instead of copy to change image size or frame rate.
  **Limit** · Container and codec combinations depend on the engine. Verify the output streams and timestamps. A successful remux alone says nothing about the quality of a separate encode.
- [Structural similarity index by Wang and colleagues](https://www.cns.nyu.edu/~lcv/ssim/) · Reviewed 2026-12-12 · For media.transcode, pin luma conversion, dynamic range, window and scale before comparing frame pairs at matched delivery bitrate.
  **Limit** · A frame average can conceal dropped frames, brief corruption and temporal flicker. Check timeline alignment and inspect worst frames.
