# glsl.render

Render Box operation · `op:glsl.render`

A GLSL ES 3.0 fragment shader rendered by headless WebGL (SwiftShader, CPU): Shadertoy style (mainImage with iTime, iResolution, iFrame) or plain (main with u_time, u_resolution).

- Source: ops.py (OPS['glsl.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fragment shader, glsl.render, shader animation, 片元着色器
- 'fragment shader' also names, in rank order: `style:shader-and-generative`

## Guidance

A GLSL ES 3.0 fragment shader rendered by headless WebGL (SwiftShader, CPU): Shadertoy style (mainImage with iTime, iResolution, iFrame) or plain (main with u_time, u_resolution). Writes out/shader.mp4, or out/frame.png at t=0 with still. Defaults 1080x1920, 4 s, 30 fps. channel0 to channel3 are PNG pictures (8-bit, at most 2048 a side: a logo, a plate, a noise tile) read as sampler2D iChannel0 to iChannel3, top row at the top, repeating. An ISF generator (Interactive Shader Format: a /*{...}*/ JSON header, then GLSL naming TIME, RENDERSIZE, isf_FragNormCoord and gl_FragColor) is read as one: its inputs take their DEFAULT, a fixed isf_inputs entry name=value (a color or point2D as comma-separated numbers), or a swing name=a..b that goes from a at the start to b at half the clip and back on a cosine, so the last frame meets the first and the clip loops with no jump (a shader that reads TIME itself loops only if its own maths does). Image, audio and multi-pass ISF shaders are refused by name. Ready MIT generators credited to VIDVOX are in https://github.com/Vidvox/ISF-Files (ISF/: Stripes, Spiral, Star, Lines, Checkerboard, Grid Warp, Sine Warp Gradient, Worley Cells); send the .fs file as the shader input and keep its CREDIT line; other files there are ports whose own licence you must read first. Best for a VJ loop set from ready ISF generators. Not for an ISF effect over footage: grade it with video.grade or image.film_look. buffer_a to buffer_d are more fragment shaders, run in that order before the image each frame, each into its own half-float target read as iBufferA to iBufferD by every pass: a pass sees itself and later buffers as they were last frame and earlier ones as written this frame (Shadertoy's order), so state carries between frames (a fluid, reaction-diffusion, trails, a feedback blur). A buffer keeps its alpha. Buffers start clear; a frame reached by a seek replays every frame from 0, so a split or still render matches a straight run and costs the frames before it. noise names textureless noise libraries from webgl-noise (Ashima Arts and Stefan Gustavson, MIT) put in front of the shader and of every buffer pass, so a shader calls them without pasting them: simplex2d, simplex3d, simplex4d (float snoise(vecN)), simplex3d_grad (float snoise(vec3, out vec3 gradient)), classic2d, classic3d, classic4d (float cnoise(vecN) and the tiling float pnoise(vecN, vecN period)), cellular2d, cellular3d (vec2 cellular(vecN): F1 and F2 distances), cellular2x2, cellular2x2x2 (faster, rougher F1), and psrdnoise2d (Gustavson and McEwan's tiling 2-D simplex with rotating gradients and derivatives: vec3 psrdnoise(vec2 pos, vec2 period, float rotation), whose rotation animates a flow that loops when it turns a whole number of times over the clip; also psdnoise, psrnoise, psnoise, srdnoise, sdnoise, srnoise and snoise(vec2)). simplex2d and psrdnoise2d both define snoise(vec2): one of them is taken, and the pair is refused before any machine. Their helpers are renamed, so a shader may keep its own mod289 or permute; a shader that defines snoise, cnoise or cellular itself must not name the library that defines it too. Best for grain, clouds, marble, fire, water, cells and flow fields drawn in the shader. Not for a fixed texture you already have: pass it as channel0. This image's default video is H.264 (x264) with AAC in MP4. This image carries GSAP (vendor/gsap.min.js), and the engine's own pages run on a paused GSAP timeline. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for GLSL fragment shaders to video. Not for vector animation: use lottie.render.

## Choice

- Best for: GLSL fragment shaders to video
- Not for: vector animation
- Instead: `lottie.render`
- Costs: cpu on cpu, start 45.0 s, 1.2 s per output_second (estimate)
- Limits: channel0 to channel3 are PNG pictures (8-bit, at most 2048 a side; wall 1800 s
- Evidence (best_for, row): ops.py OPS['glsl.render'] guidance
- Evidence (costs, estimate): design estimate: web.capture's measured 3XL rate for a WebGL page
- Evidence (limits, row): ops.py OPS['glsl.render'] params and guidance
- Evidence (instead, row): ops.py OPS['lottie.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [GLSL](../format/glsl.md) (`format:glsl`) uses this
- [webgl-noise (with psrdnoise)](../repo/ashima--webgl-noise.md) (`repo:ashima/webgl-noise`) uses this
- [msdfgen](../repo/chlumsky--msdfgen.md) (`repo:chlumsky/msdfgen`) uses this
- [GL Transitions](../repo/gl-transitions--gl-transitions.md) (`repo:gl-transitions/gl-transitions`) uses this
- [glsl-studies](../repo/gokayfem--glsl-studies.md) (`repo:gokayfem/glsl-studies`) uses this
- [Shader Skills](../repo/gokayfem--shader-skills.md) (`repo:gokayfem/shader-skills`) uses this
- [Tony McMapface](../repo/h3r2tic--tony-mc-mapface.md) (`repo:h3r2tic/tony-mc-mapface`) uses this
- [wgpu-shadertoy](../repo/pygfx--shadertoy.md) (`repo:pygfx/shadertoy`) uses this
- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-game-vfx-and-particle-effect](../skill/render-box-game-vfx-and-particle-effect.md) (`skill:render-box-game-vfx-and-particle-effect`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-threejs](../skill/render-box-threejs.md) (`skill:render-box-threejs`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Film damage and leader](../style/analog-film-and-archive--film-damage-and-leader.md) (`style:analog-film-and-archive/film-damage-and-leader`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Impact frames and effects animation](../style/anime--impact-frames-and-effects-animation.md) (`style:anime/impact-frames-and-effects-animation`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this
- [Halftone dots](../style/dither-halftone-ascii-and-1-bit--halftone-dots.md) (`style:dither-halftone-ascii-and-1-bit/halftone-dots`) uses this
- [Risograph two-ink](../style/dither-halftone-ascii-and-1-bit--risograph-two-ink.md) (`style:dither-halftone-ascii-and-1-bit/risograph-two-ink`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Analog horror broadcast](../style/glitch-crt-and-y2k-screen--analog-horror-broadcast.md) (`style:glitch-crt-and-y2k-screen/analog-horror-broadcast`) uses this
- [CRT monitor](../style/glitch-crt-and-y2k-screen--crt-monitor.md) (`style:glitch-crt-and-y2k-screen/crt-monitor`) uses this
- [Digital glitch burst](../style/glitch-crt-and-y2k-screen--digital-glitch-burst.md) (`style:glitch-crt-and-y2k-screen/digital-glitch-burst`) uses this
- [Pixel sort](../style/glitch-crt-and-y2k-screen--pixel-sort.md) (`style:glitch-crt-and-y2k-screen/pixel-sort`) uses this
- [Vaporwave](../style/glitch-crt-and-y2k-screen--vaporwave.md) (`style:glitch-crt-and-y2k-screen/vaporwave`) uses this
- [VHS tape](../style/glitch-crt-and-y2k-screen--vhs-tape.md) (`style:glitch-crt-and-y2k-screen/vhs-tape`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Comic-print 3D (Spider-Verse look)](../style/hand-painted-3d--comic-print-3d-spider-verse-look.md) (`style:hand-painted-3d/comic-print-3d-spider-verse-look`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Liquid motion](../style/motion-graphics--liquid-motion.md) (`style:motion-graphics/liquid-motion`) uses this
- [Transition pack](../style/motion-graphics--transition-pack.md) (`style:motion-graphics/transition-pack`) uses this
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`) uses this
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`) uses this
- [Concentric pulse](../style/op-art-optical--concentric-pulse.md) (`style:op-art-optical/concentric-pulse`) uses this
- [Moire overlay](../style/op-art-optical--moire-overlay.md) (`style:op-art-optical/moire-overlay`) uses this
- [Stripe warp](../style/op-art-optical--stripe-warp.md) (`style:op-art-optical/stripe-warp`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Ink wash landscape](../style/painted-watercolour-and-matte--ink-wash-landscape.md) (`style:painted-watercolour-and-matte/ink-wash-landscape`) uses this
- [Watercolour wash and ink bleed](../style/painted-watercolour-and-matte--watercolour-wash-and-ink-bleed.md) (`style:painted-watercolour-and-matte/watercolour-wash-and-ink-bleed`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Banknote engraving](../style/pen-and-ink-and-engraving--banknote-engraving.md) (`style:pen-and-ink-and-engraving/banknote-engraving`) uses this
- [Clear-line comic](../style/pen-and-ink-and-engraving--clear-line-comic.md) (`style:pen-and-ink-and-engraving/clear-line-comic`) uses this
- [Cross-hatching](../style/pen-and-ink-and-engraving--cross-hatching.md) (`style:pen-and-ink-and-engraving/cross-hatching`) uses this
- [Stippling](../style/pen-and-ink-and-engraving--stippling.md) (`style:pen-and-ink-and-engraving/stippling`) uses this
- [Woodcut and linocut](../style/pen-and-ink-and-engraving--woodcut-and-linocut.md) (`style:pen-and-ink-and-engraving/woodcut-and-linocut`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [Synthwave sunset and grid](../style/retro-80s-and-90s-broadcast--synthwave-sunset-and-grid.md) (`style:retro-80s-and-90s-broadcast/synthwave-sunset-and-grid`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Hologram and interface read-out](../style/sci-fi-and-hard-surface--hologram-and-interface-read-out.md) (`style:sci-fi-and-hard-surface/hologram-and-interface-read-out`) uses this
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`) uses this
- [Audio-reactive visuals](../style/shader-and-generative--audio-reactive-visuals.md) (`style:shader-and-generative/audio-reactive-visuals`) uses this
- [Fractals](../style/shader-and-generative--fractals.md) (`style:shader-and-generative/fractals`) uses this
- [Noise gradients](../style/shader-and-generative--noise-gradients.md) (`style:shader-and-generative/noise-gradients`) uses this
- [Ray-marched distance fields](../style/shader-and-generative--ray-marched-distance-fields.md) (`style:shader-and-generative/ray-marched-distance-fields`) uses this
- [Reaction-diffusion and cellular](../style/shader-and-generative--reaction-diffusion-and-cellular.md) (`style:shader-and-generative/reaction-diffusion-and-cellular`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Comic-print animation](../style/toon-and-cel--comic-print-animation.md) (`style:toon-and-cel/comic-print-animation`) uses this
- [Manga screentone](../style/toon-and-cel--manga-screentone.md) (`style:toon-and-cel/manga-screentone`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this
- [Colour vector](../style/vector-display-wireframe--colour-vector.md) (`style:vector-display-wireframe/colour-vector`) uses this
- [Green phosphor](../style/vector-display-wireframe--green-phosphor.md) (`style:vector-display-wireframe/green-phosphor`) uses this
- [Radar sweep](../style/vector-display-wireframe--radar-sweep.md) (`style:vector-display-wireframe/radar-sweep`) uses this
- [White-blue arcade](../style/vector-display-wireframe--white-blue-arcade.md) (`style:vector-display-wireframe/white-blue-arcade`) uses this
- [Waves, optics and fields](../system/waves-optics-and-fields.md) (`system:waves-optics-and-fields`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Khronos OpenGL ES Shading Language 3.00 specification](https://registry.khronos.org/OpenGL/specs/es/3.0/GLSL_ES_Specification_3.00.pdf) · Reviewed 2026-12-12 · For glsl.render, use fragment coordinates and the known viewport to derive the expected pixel location of the moving disc.
  **Limit** · Resolve vertical orientation and pixel-center conventions before scoring. Separate spatial error from an off-by-one frame clock.
- [Khronos WebGL 2 context and shader pipeline](https://registry.khronos.org/webgl/specs/latest/2.0/) · Reviewed 2026-12-12 · glsl.render compiles a fragment shader on WebGL 2 with a worker vertex shader. It accepts GLSL ES 3.00 or wraps a Shadertoy mainImage entry.
  **Limit** · Other declared versions are refused. The wrapper does not provide the complete Shadertoy runtime or arbitrary GPU features.
