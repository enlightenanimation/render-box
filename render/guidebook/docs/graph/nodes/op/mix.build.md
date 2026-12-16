# mix.build

Render Box operation · `op:mix.build`

Mixes a .mix.json over the timeline's lanes: {profile, lanes: {dialogue, music, foley, ambience: {gain_db, clips: [{src, at_s, in_s, dur_s, gain_db, pan, fade_in_s, fade_out_s}]}}, duck, room, masking, duration_s, rate}. Each src is one...

- Source: ops.py (OPS['mix.build'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio mixing, mix stems, mix.build, mixdown, 混音

## Guidance

Mixes a .mix.json over the timeline's lanes: {profile, lanes: {dialogue, music, foley, ambience: {gain_db, clips: [{src, at_s, in_s, dur_s, gain_db, pan, fade_in_s, fade_out_s}]}}, duck, room, masking, duration_s, rate}. Each src is one of the call's audio inputs. profile: film (-27 LUFS +-2, -2 dBTP), broadcast (-23 +-1, -1), streaming (-16 +-1, -1), social (-14 +-1, -1), or {lufs, tolerance_lu, true_peak_dbtp}; loudness is the whole programme's, BS.1770-4. duck {lanes (default music and ambience), depth_db 9, attack_ms 30, release_ms 300, threshold_dbfs -45, hold_ms 150} lowers those lanes while dialogue speaks, through gaps up to hold_ms. room {ir: an IR audio input or {rt60_s, predelay_ms, seed} for a synthetic room, sends: {lane: dB}} adds a room stem. One master gain meets the profile, and a look-ahead peak limiter holds the ceiling; its gain applies to every stem. Writes out/stems/<lane>.wav (float, summing to the mix), out/mix.wav (bits 24, default, or 32), out/mix.json (the gains and per-band dialogue ratios) and out/metrics.json. Blockers: loudness in the profile's window, true peak, clipping, the stems nulling against the mix, dialogue_band_index (dialogue above the rest in the 250 Hz to 4 kHz octaves, importance-weighted, at least masking.min_index, default 0.7; misses located by time) and, given reference (an earlier mix.wav), the re-render nulling against it. Warning: the limiter taking more than 6 dB. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for mixing dialogue, music, foley lanes. Not for resolving cue times: use sound.cues.

## Choice

- Best for: mixing dialogue, music, foley lanes
- Not for: resolving cue times
- Instead: `sound.cues`
- Costs: cpu on cpu, start 45.0 s, 0.02 s per input_second (estimate)
- Limits: duck {lanes (default music and ambience), depth_db 9, attack_ms 30, release_ms 300, threshold_dbfs -45, hold_ms 150} lowers those lanes whil; each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['mix.build'] guidance
- Evidence (costs, estimate): design estimate: decoding, placing and summing in float32, one FFT convolution for the room, a block limiter and an STFT for the masking check
- Evidence (limits, row): ops.py OPS['mix.build'] params and guidance
- Evidence (instead, row): ops.py OPS['sound.cues'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mix.build: writes out/mix.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row mix.build: writes out/mix.wav

## Linked from

- [Pyroomacoustics](../repo/lcav--pyroomacoustics.md) (`repo:lcav/pyroomacoustics`) uses this
- [ffmpeg-normalize](../repo/slhck--ffmpeg-normalize.md) (`repo:slhck/ffmpeg-normalize`) uses this
- [render-box-app-and-website-demo](../skill/render-box-app-and-website-demo.md) (`skill:render-box-app-and-website-demo`) uses this
- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-data-and-documentary-story](../skill/render-box-data-and-documentary-story.md) (`skill:render-box-data-and-documentary-story`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-box-templated-batch-video](../skill/render-box-templated-batch-video.md) (`skill:render-box-templated-batch-video`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Chalkboard](../style/hand-drawn-sketch-and-doodle--chalkboard.md) (`style:hand-drawn-sketch-and-doodle/chalkboard`) uses this
- [Storyboard and animatic sketch](../style/hand-drawn-sketch-and-doodle--storyboard-and-animatic-sketch.md) (`style:hand-drawn-sketch-and-doodle/storyboard-and-animatic-sketch`) uses this
- [Whiteboard explainer](../style/hand-drawn-sketch-and-doodle--whiteboard-explainer.md) (`style:hand-drawn-sketch-and-doodle/whiteboard-explainer`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Lyric typography edit](../style/kinetic-typography--lyric-typography-edit.md) (`style:kinetic-typography/lyric-typography-edit`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Kids TV bumper](../style/memphis-design--kids-tv-bumper.md) (`style:memphis-design/kids-tv-bumper`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Cut-out title sequence](../style/mid-century-modern--cutout-title-sequence.md) (`style:mid-century-modern/cutout-title-sequence`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Apple-style product motion](../style/motion-graphics--apple-style-product-motion.md) (`style:motion-graphics/apple-style-product-motion`) uses this
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`) uses this
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Storybook illustration](../style/painted-watercolour-and-matte--storybook-illustration.md) (`style:painted-watercolour-and-matte/storybook-illustration`) uses this
- [Watercolour wash and ink bleed](../style/painted-watercolour-and-matte--watercolour-wash-and-ink-bleed.md) (`style:painted-watercolour-and-matte/watercolour-wash-and-ink-bleed`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`) uses this
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en) · Reviewed 2026-12-12 · For mix.build, check integrated programme loudness and true peak with an independent BS.1770-5 meter. The worker describes its own measurements against BS.1770-4.
  **Limit** · The built-in report does not establish revision 5 compliance. Check dialogue clarity, ducking and channel layout separately.
- [EBU R 128](https://tech.ebu.ch/publications/r128) · Reviewed 2026-12-12 · For mix.build, the broadcast preset targets −23 LUFS with a −1 dBTP ceiling. Check the destination’s EBU R 128 requirements on the delivered mix.
  **Limit** · The preset allows ±1 LU. R 128 limits that allowance to cases where the target is impractical. Linear production and distribution can require different peak ceilings.
