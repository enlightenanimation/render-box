# ffmpeg.run

Render Box operation · `op:ffmpeg.run`

Raw ffmpeg arguments on the CPU, behind an allowlist of options, codecs, filters and formats (no GPL encoder or filter); inputs are the call's, outputs go under out/. A drawtext that names no font file draws in DejaVu Sans Bold; for...

- Source: ops.py (OPS['ffmpeg.run'])
- Status: offered
- State: files
- Operation version 2
- Eligible workers in preference order · cpu
- Also called: FFmpeg command, ffmpeg, filter graph, 音视频命令
- 'ffmpeg' also names, in rank order: `tool:ffmpeg`

## Guidance

Raw ffmpeg arguments on the CPU, behind an allowlist of options, codecs, filters and formats (no GPL encoder or filter); inputs are the call's, outputs go under out/. A drawtext that names no font file draws in DejaVu Sans Bold; for another face send its font file as an input and name it in fontfile. Prefer media.transcode, video.frames or audio.process. To compare encodes, send one call with items, one args each, so each runs on its own machine at once. Encoders here include libsvtav1, libopenh264, libopus, aac, libwebp. For H.264 (x264), HEVC and VP9 use media.transcode. State: files. A file selected for reuse as a source asset is taken whole, never merged. Best for raw FFmpeg argv when no named op fits. Not for plain transcodes: use media.transcode.

## Choice

- Best for: raw FFmpeg argv when no named op fits
- Not for: plain transcodes
- Instead: `media.transcode`
- Costs: cpu on cpu, start 45.0 s, 0.4 s per input_second (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['ffmpeg.run'] guidance
- Evidence (costs, estimate): design estimate for a 1080p libopenh264 encode on 16 vCPU
- Evidence (limits, row): ops.py OPS['ffmpeg.run'] params and guidance
- Evidence (instead, row): ops.py OPS['media.transcode'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row ffmpeg.run: its guidance names ffmpeg

## Linked from

- [ffmpeg-skill](../repo/kajisho5--ffmpeg-skill.md) (`repo:kajisho5/ffmpeg-skill`) alternative to this
- [Movis](../repo/rezoo--movis.md) (`repo:rezoo/movis`) uses this
- [render-box](../skill/render-box.md) (`skill:render-box`) uses this
- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-app-and-website-demo](../skill/render-box-app-and-website-demo.md) (`skill:render-box-app-and-website-demo`) uses this
- [render-box-architecture-and-interior-walkthrough](../skill/render-box-architecture-and-interior-walkthrough.md) (`skill:render-box-architecture-and-interior-walkthrough`) uses this
- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-data-and-documentary-story](../skill/render-box-data-and-documentary-story.md) (`skill:render-box-data-and-documentary-story`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-exploded-view-assembly-film](../skill/render-box-exploded-view-assembly-film.md) (`skill:render-box-exploded-view-assembly-film`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-generators](../skill/render-box-generators.md) (`skill:render-box-generators`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-hosted-voice-music-and-effects](../skill/render-box-hosted-voice-music-and-effects.md) (`skill:render-box-hosted-voice-music-and-effects`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-lottie-thorvg](../skill/render-box-lottie-thorvg.md) (`skill:render-box-lottie-thorvg`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-map-story-and-terrain-flythrough](../skill/render-box-map-story-and-terrain-flythrough.md) (`skill:render-box-map-story-and-terrain-flythrough`) uses this
- [render-box-molecular-and-cellular-animation](../skill/render-box-molecular-and-cellular-animation.md) (`skill:render-box-molecular-and-cellular-animation`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-museum-object-study](../skill/render-box-museum-object-study.md) (`skill:render-box-museum-object-study`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-physics-experiment-explainer](../skill/render-box-physics-experiment-explainer.md) (`skill:render-box-physics-experiment-explainer`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-scientific-dataset-visualization](../skill/render-box-scientific-dataset-visualization.md) (`skill:render-box-scientific-dataset-visualization`) uses this
- [render-box-screen-or-sign-replacement](../skill/render-box-screen-or-sign-replacement.md) (`skill:render-box-screen-or-sign-replacement`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-studio](../skill/render-box-studio.md) (`skill:render-box-studio`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-box-templated-batch-video](../skill/render-box-templated-batch-video.md) (`skill:render-box-templated-batch-video`) uses this
- [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this
- [render-studio-frames-are-film](../skill/render-studio-frames-are-film.md) (`skill:render-studio-frames-are-film`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [render-studio-score-sound](../skill/render-studio-score-sound.md) (`skill:render-studio-score-sound`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [render-studio-voice](../skill/render-studio-voice.md) (`skill:render-studio-voice`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Paper cut-out](../style/2d-cut-out-and-rigged-puppet--paper-cut-out.md) (`style:2d-cut-out-and-rigged-puppet/paper-cut-out`) uses this
- [Rubber hose](../style/2d-cut-out-and-rigged-puppet--rubber-hose.md) (`style:2d-cut-out-and-rigged-puppet/rubber-hose`) uses this
- [Silhouette and shadow puppet](../style/2d-cut-out-and-rigged-puppet--silhouette-and-shadow-puppet.md) (`style:2d-cut-out-and-rigged-puppet/silhouette-and-shadow-puppet`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Abstract ring and spline loops](../style/abstract-3d-motion-design--abstract-ring-and-spline-loops.md) (`style:abstract-3d-motion-design/abstract-ring-and-spline-loops`) uses this
- [Marble run and ball course](../style/abstract-3d-motion-design--marble-run-and-ball-course.md) (`style:abstract-3d-motion-design/marble-run-and-ball-course`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Fighting-game 2D-look 3D](../style/anime--fighting-game-2d-look-3d.md) (`style:anime/fighting-game-2d-look-3d`) uses this
- [Game-anime toon](../style/anime--game-anime-toon.md) (`style:anime/game-anime-toon`) uses this
- [Impact frames and effects animation](../style/anime--impact-frames-and-effects-animation.md) (`style:anime/impact-frames-and-effects-animation`) uses this
- [Luminous painted-sky anime](../style/anime--luminous-painted-sky-anime.md) (`style:anime/luminous-painted-sky-anime`) uses this
- [Nineties retro cel](../style/anime--nineties-retro-cel.md) (`style:anime/nineties-retro-cel`) uses this
- [Painterly pastoral anime](../style/anime--painterly-pastoral-anime.md) (`style:anime/painterly-pastoral-anime`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Four-colour newsprint](../style/comic-book-and-ben-day--four-colour-newsprint.md) (`style:comic-book-and-ben-day/four-colour-newsprint`) uses this
- [Black-and-white screentone](../style/comic-book-and-ben-day--screentone-black-and-white.md) (`style:comic-book-and-ben-day/screentone-black-and-white`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Child's drawing](../style/crayon-and-oil-pastel--childs-drawing.md) (`style:crayon-and-oil-pastel/childs-drawing`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this
- [Ordered dither (retro screen)](../style/dither-halftone-ascii-and-1-bit--ordered-dither-retro-screen.md) (`style:dither-halftone-ascii-and-1-bit/ordered-dither-retro-screen`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Analog horror broadcast](../style/glitch-crt-and-y2k-screen--analog-horror-broadcast.md) (`style:glitch-crt-and-y2k-screen/analog-horror-broadcast`) uses this
- [Datamosh](../style/glitch-crt-and-y2k-screen--datamosh.md) (`style:glitch-crt-and-y2k-screen/datamosh`) uses this
- [VHS tape](../style/glitch-crt-and-y2k-screen--vhs-tape.md) (`style:glitch-crt-and-y2k-screen/vhs-tape`) uses this
- [Y2K and early-web graphics](../style/glitch-crt-and-y2k-screen--y2k-and-early-web-graphics.md) (`style:glitch-crt-and-y2k-screen/y2k-and-early-web-graphics`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Tilt-shift miniature](../style/isometric-and-miniature--tilt-shift-miniature.md) (`style:isometric-and-miniature/tilt-shift-miniature`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Big captions](../style/kinetic-typography--big-captions.md) (`style:kinetic-typography/big-captions`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [N64-style soft low poly](../style/low-poly-voxel-and-ps1-retro--n64-style-soft-low-poly.md) (`style:low-poly-voxel-and-ps1-retro/n64-style-soft-low-poly`) uses this
- [PS1 retro](../style/low-poly-voxel-and-ps1-retro--ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro/ps1-retro`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Limited animation short](../style/mid-century-modern-cartoon--limited-animation-short.md) (`style:mid-century-modern-cartoon/limited-animation-short`) uses this
- [Overprint picture book](../style/mid-century-modern-cartoon--overprint-picture-book.md) (`style:mid-century-modern-cartoon/overprint-picture-book`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Night city and neon](../style/photoreal-3d--night-city-and-neon.md) (`style:photoreal-3d/night-city-and-neon`) uses this
- [Studio product shot](../style/photoreal-3d--studio-product-shot.md) (`style:photoreal-3d/studio-product-shot`) uses this
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`) uses this
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`) uses this
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`) uses this
- [Roman floor mosaic](../style/stained-glass-and-mosaic--roman-floor-mosaic.md) (`style:stained-glass-and-mosaic/roman-floor-mosaic`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Two-layer political stencil](../style/stencil-and-spray-paint--two-layer-political-stencil.md) (`style:stencil-and-spray-paint/two-layer-political-stencil`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Comic-print animation](../style/toon-and-cel--comic-print-animation.md) (`style:toon-and-cel/comic-print-animation`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this
- [Landscape and famous places](../style/ukiyo-e-and-japanese-woodblock--landscape-and-famous-places.md) (`style:ukiyo-e-and-japanese-woodblock/landscape-and-famous-places`) uses this
- [Shin-hanga twilight](../style/ukiyo-e-and-japanese-woodblock--shin-hanga-twilight.md) (`style:ukiyo-e-and-japanese-woodblock/shin-hanga-twilight`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg trim filters](https://ffmpeg.org/ffmpeg-filters.html#trim) · Reviewed 2026-12-12 · For ffmpeg.run, specify the video and audio cut boundaries and the shared presentation timestamp origin.
  **Limit** · trim and atrim preserve timestamps. If rebasing is needed, preserve the intended inter-stream offset and verify the decoded flash and click on one clock.
- [ffprobe reference](https://ffmpeg.org/ffprobe.html) · Reviewed 2026-12-12 · For ffmpeg.run, inspect the finished file separately with ffprobe. Compare stream time bases and per-frame timestamps against the expected timeline when investigating gaps.
  **Limit** · Metadata cannot reveal which samples contain the click. Compare against the audible signal and visible flash.
