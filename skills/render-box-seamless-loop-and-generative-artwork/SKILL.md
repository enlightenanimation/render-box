---
name: render-box-seamless-loop-and-generative-artwork
description: Make a perfect loop or a generative artwork from code - a shader field, a flow field, a packing, plotter lines, a small 3D mechanism or a pixel scene - whose last frame leads into the first, with the seed recorded, as MP4, WebM, GIF, a high-resolution still or SVG. Use it for "a satisfying loop for my feed", "generative art from code as a GIF and a print", "a looping background for the website hero", "a daily creative-coding piece", "an 8-second vertical loop for a music page". Not for graphics driven by a soundtrack, a piece the viewer controls or a physics experiment seen once.
---

# Seamless loop and generative artwork

Use it when the loop or the system is the artwork. Send graphics driven by a soundtrack to `render-box-audio-visualizer-and-lyric-video`, a piece the viewer controls to `render-box-interactive-piece`, and a physics experiment seen once to `render-box-simulation-study`. The engines are in `render-box-glsl`, `render-box-threejs`, `render-box-procedural` and `render-box-timefunc`.

## What done looks like

- A loop of 3 to 10 seconds whose last frame leads into the first with no visible seam, as MP4 or WebM and as GIF (15 to 25 fps, 480 to 720 px, under about 8 MB); 1:1 or 4:5 for feeds, 9:16 for stories, 16:9 for backgrounds.
- For generative pieces also a still of at least 4000 px on the long side, or an SVG, with the seed and parameters that made it.
- Checks passed: the frame after the last equals the first; no drift across three plays joined end to end; the same seed gives the same picture; the palette holds the planned number of colours.

## Define the look first

- **The one system:** a flow field, a packing, a family of curves, a tiling, a shader field, a small 3D mechanism, a pixel scene.
- **Style:** Shader and generative, Plotter and geometric line art, Abstract 3D motion design, Pixel art, Dither, halftone, ASCII and 1-bit, Isometric and miniature, or Low poly, voxel and PS1 retro.
- **Loop length in frames** and how time closes: every animated value is a function of `t = frame / frames` through a full turn.
- **Palette** of two to five colours, a fixed seed, the outputs wanted.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Pixel art, sub-look Console 8-bit: goal: A 6-second seamless loop in Pixel art, square, with its seed recorded · look: palette: 16 colours; Camera and format: 320x180 enlarged 6x; Motion: 4 to 8 frames per action; Author at 320x180, clean with `image.pixel_clean` and the palette, enlarge by whole numbers only, move in whole pixels; Loop: every motion is periodic over the loop: 4, 6 or 8 s at 30 fps, the frame after the last equal to the first · fixed: what the person supplied (product, logo, footage, words, data) · checks: `measure.visual` (expect same) between frame 0 and the frame after the last; the same seed renders a matching first frame twice; the frame uses at most the 16 palette colours; then seen: it reads at phone size and nothing looks unfinished · judge at: frames 0, 60, 120, 180 and the frame after the last · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-seamless-loop-and-generative-artwork`; the style file, here `docs/styles/pixel-art.md`; `render-box-glsl` (for `glsl.render`); `render-box-vision-measure` (for `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with seamless loop and generative artwork"}`; `docs_list {q: "what number passes for seamless loop and generative artwork"}`; `docs_list {q: "what should I do first on seamless loop and generative artwork"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/loop.frag` · `src/palette.json`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `glsl.render {shader: "src/loop.frag", fps: 30, seconds: 8}` as saved in the recipe; it writes the loop as video. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 0, 60, 120, 180 and the frame after the last: `measure.visual` of frame 0 against the frame after the last, expect same; the same seed gives a matching first frame twice; 16 colours at most. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey shapes with final timing and framing, check: the loop closes; timing approved · 2 one look frame in Pixel art, approved before motion, check: 16 colours at most; approved before motion · 3 a second layer moving at a different whole-number rate (lookup), check: both rates are whole numbers of the loop; it still closes · 4 a palette cycle across the loop (lookup), check: the cycle returns to its first colours · 5 parallax scrolling layers and sub-pixel animation (lookup), check: steps are whole pixels at output size. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: the loop repeats with no join by construction. Not for a generator, whose end frame does not meet its start: use the periodic code route.

## Steps

1. **Close time.** Write the sketch so that motion uses `sin` and `cos` of `2πt`, noise is sampled on a circle in noise space so it returns to its start, rotations are whole turns, and particle systems are pre-warmed or mirrored. Never use elapsed seconds.
2. **First frames.** Render frame 0, the middle and the last with `glsl.render {shader, still}`, `web.snapshot` or `blender.preview`. Judge composition and palette before motion.
3. **Seam test.** Render the full loop small. Compare the frame after the last with frame 0: `measure.visual` with `candidate` the extra frame, `reference` frame 0 and `expect: "same"` (it reads at most 640 px wide), or a pixel difference in `sandbox.run` that must be near zero. Join three plays with `media.concat` and watch the joins.
4. **Variation.** Run several seeds or parameter sets as items of one call and tile them with `image.sheet`. Pick one and record its seed.
5. **Final render** at full size; the still at high resolution, with `svg.render` for vector work.
6. **Encode** with `media.transcode {container}`: MP4 or WebM, and a GIF (`container: "gif"`).

A worked source for the smallest version is in `examples/common/grid/seamless-loop-and-generative-artwork/` (written from reading, not run).

## Add complexity in this order

1. One shape moving through a full turn.
2. Many shapes with phase offsets.
3. A second frequency at a whole-number ratio.
4. Noise on a circle.
5. Colour cycling within the palette.
6. Depth, light or shadow.
7. Grain or dither as a final pass.

## Sub-kinds

- **Shader loop:** one fragment shader (a Shadertoy-style `mainImage` or a plain `main`) in `glsl.render {width, height, fps, seconds}`, up to 120 seconds; time wraps through `2πt`. Textures and multi-buffer shaders are not offered.
- **Plotter-style piece:** lines only; the loop is lines drawing on or a parameter sweeping; SVG is the main output.
- **Satisfying 3D loop:** simple objects acting on each other in sequence, about 300 frames, whole-turn rotations, baked simulations whose end equals the start (`blender.render`).
- **Pixel scene loop:** cycles of 4 to 12 frames, parallax layers moving at speeds that divide the loop length; all frames through one `image.pixel_clean` call.
- **Website background:** very low contrast, 6 to 10 seconds, a small file.
- **Daily prompt series:** a fixed format and palette family across the series; one idea a day.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | core | Spinning model or tiny scene at 12 to 15 fps; low frame size upscaled without smoothing. | no vertex-snap and affine-warp shader preset |
| Isometric and miniature (`isometric-and-miniature`) | core | A small room or block with one or two looping actions; the classic satisfying loop. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | core | Whole-turn rotations and baked simulations whose end state equals the start. | nothing |
| Pixel art (`pixel-art`) | core | Four to twelve frame cycles at native size; parallax layers loop at whole-pixel speeds. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | core | Keep the pattern fixed to the screen so it does not crawl between frames. | no dither operation; the pass is hand-written each time |
| Shader and generative (`shader-and-generative`) | core | Time enters only as sine and cosine of a full turn, so frame N equals frame 0. | multi-buffer shaders are not supported |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | core | Fixed seed, one system, one or two inks; export the SVG still beside the loop. | nothing |
| Photoreal 3D (`photoreal-3d`) | works | Works if every animated value returns to its start by the last frame. | nothing |
| Stylized 3D (`stylized-3d`) | works | Works if every animated value returns to its start by the last frame. | nothing |
| Toon and cel (`toon-and-cel`) | works | Works if every animated value returns to its start by the last frame. | no packaged toon shader and outline preset |
| Anime (`anime`) | works | Works if every animated value returns to its start by the last frame. | face shadow map and on-twos retime are not packaged |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Works if every animated value returns to its start by the last frame. | no watercolour pigment simulation |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Works if every animated value returns to its start by the last frame. | no paper and clay texture kit |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works if every animated value returns to its start by the last frame. | no line-boil helper |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Works if every animated value returns to its start by the last frame. | hatching post-process is not in the image |
| Flat vector (`flat-vector`) | works | Works if every animated value returns to its start by the last frame. | nothing |
| Motion graphics (`motion-graphics`) | works | Works if every animated value returns to its start by the last frame. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Works if every animated value returns to its start by the last frame. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Works if every animated value returns to its start by the last frame. | no caustics or dispersion preset |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Works if every animated value returns to its start by the last frame. | datamosh needs a bitstream edit that `ffmpeg.run` may not allow; not verified |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works if every animated value returns to its start by the last frame. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Hard to close the loop cleanly in this look. | brushstroke extension is not in the image |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Hard to close the loop cleanly in this look. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | Hard to close the loop cleanly in this look. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Hard to close the loop cleanly in this look. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Hard to close the loop cleanly in this look. | no camera-path helper for splat scenes |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | One cell of travel a loop unit closes the loop. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Loop length is a whole number of mechanism cycles. | nothing |

## Sound

Optional: a bed whose length equals the loop and whose end joins its start with no click; else silent. -16 if present.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Seam | `measure.visual` on the frame after the last against frame 0 | `expect: "same"` |
| Drift | three plays joined with `media.concat` | no visible join |
| Repeatable | two renders from one seed, `measure.replay` or a pixel difference | equal |
| Palette | unique colours counted in `sandbox.run` | the planned number |
| GIF | `media.probe` | 15 to 25 fps, 480 to 720 px, under about 8 MB |

## Not available yet

- Shaders with textures, several buffers or feedback from the previous frame.
- A shader function library and tiling periodic-noise library as part of the image: paste the functions you need into the one shader.
- Plotter tools that merge, sort and simplify SVG paths; a path-boolean library outside a page's `vendor/` folder.
- A dither pass as an operation: write it in the shader or in `sandbox.run`.
