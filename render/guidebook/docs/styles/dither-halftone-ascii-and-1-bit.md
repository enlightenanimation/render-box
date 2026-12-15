---
name: dither-halftone-ascii-and-1-bit
title: Dither, halftone, ASCII and 1-bit
description: Tone is shown by a pattern of a few flat colours instead of smooth shades: dots, a threshold grid or characters, and the pattern itself is the style.
aliases: dithering, dither effect, halftone, halftone dots, ascii art, ascii video, 1-bit, one bit graphics, bayer dither, risograph, riso print, newsprint dots, obra dinn style, 抖动效果, 半色调, 字符画, photocopied, photocopier, black dots, dot pattern, dot patterns, one-bit
not: Hand-placed pixels belong to Pixel art; a small palette without a pattern belongs to Limited palette and noir.
---

# Dither, halftone, ASCII and 1-bit

Tone is shown by a pattern of a few flat colours instead of by smooth shades. The pattern itself (dots, a threshold grid, characters) is the style.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **ASCII and glyph cells.** 8 by 8 px cells, ten glyphs by brightness, line characters on edges, one monospace font. Also called ascii art, text art video. Differs by: Cell 8 by 8 px; one source pixel per cell; Ramp of ten glyphs from space to a dense character; Edge cells use line characters by gradient direction; One monospace font; optional colour from the source; Update at 12 to 15 fps to stop flicker. Route: `web.capture` or `sandbox.run`. Tell it apart by: Glyphs sit on a fixed grid; tesseract in `sandbox.run` on a crop reads characters from the ramp; Against Ordered dither: cells hold letterforms.
- **Bitmap texture.** Hard threshold with coarse noise or diffusion at 150 to 300% scale, high contrast, off-white paper. Also called bitmap effect, photocopy, brutalist poster. Differs by: Hard threshold at 45 to 55% after raising contrast; Coarse noise or diffusion at 150 to 300% scale; Off-white paper and one ink; Large type over the image; Stills, or held for a second or more. Route: `sandbox.run` (Pillow). Tell it apart by: Two colours; Dot structure is irregular (no spectral peak); Against Halftone: no regular grid.
- **Halftone dots.** Dots on a 45 degree grid, radius by darkness (sqrt of 1 minus brightness), cell 6 to 12 px, one or two inks. Also called newspaper dots, comic dots, retro print. Differs by: Grid rotated 45 degrees; cell 6 to 12 px at 1080p; Dot radius = cell times 0.5 times sqrt(1 minus brightness); One ink on paper tint, or two inks at 15 and 75 degrees; Grid fixed to the screen; Raise source contrast first. Route: `glsl.render` or `sandbox.run`. Tell it apart by: Dot centres sit on a regular grid (peak in the frequency spectrum at the cell pitch); Two colours per ink layer; Against Ordered dither: round dots that vary in size.
- **Ordered dither.** Bayer 4 by 4 or 8 by 8 threshold fixed to the screen, two tints, source reduced to 320 px wide. Also called bayer dither, old mac look, obra dinn style. Differs by: Reduce the source to 320 px wide; Bayer 4 by 4 or 8 by 8 threshold, fixed to the screen; Two tints (not pure black and white); Enlarge by a whole number with `flags=neighbor`; In ffmpeg: `palettegen` then `paletteuse=dither=bayer:bayer_scale=3`. Route: any render > `sandbox.run` or `ffmpeg.run` (paletteuse bayer); Surface-fixed dither needs Shader to RGB, so it is EEVEE route only (GPU machines, being built); on Cycles the dither is a post pass. Tell it apart by: Exactly two colours per frame before encoding; Static areas are identical frame to frame; Against Halftone: square pixels of one size.
- **Risograph two-ink.** Two spot inks (for example pink and blue) each halftoned at a different angle, misregistered by 2 to 4 px, grain. Also called riso print, duotone print. Differs by: Two spot inks, each a halftone of one channel at different angles (15 and 75 degrees); Multiply blend on paper tint; Misregistration of 2 to 4 px between inks; Grain 4 to 6% inside ink only; Overprint makes the third colour. Route: `sandbox.run` or `glsl.render`. Tell it apart by: Three ink colours plus paper after quantising; Layer offset measurable at edges; Against Halftone dots: two layers and overprint.

## What makes it read

1. A small fixed palette: 2 to 8 colours, chosen first.
2. The pattern has one scale across the frame, a whole number of output pixels per cell.
3. The pattern does not crawl: it is fixed to the screen (or to the surface) from frame to frame.
4. Source contrast is pushed before dithering, so there are real blacks, real whites and a middle that dithers.
5. The source is small (640 by 360 or less) and enlarged without smoothing.
6. Halftone dots are round and on a grid rotated 15, 45 or 75 degrees; dot spacing 6 to 12 px at 1080p.
7. ASCII uses one monospace font, cells 8 to 16 px wide, and a ramp ordered by ink coverage.
8. Two tints, not pure black and white, unless the brief says so (for example #1B1B2F and #E8E3D0).

## Define the look first

- Palette: default 2 colours for 1-bit; 4 for a handheld-console feel.
- Pattern: default Bayer 4x4 for motion, blue noise for soft images, Atkinson for stills.
- Scale: default source 480 by 270, enlarged 4x.
- Source: what is being dithered (a 3D render, footage, a gradient, a shader). Light it with hard contrast.
- Motion: default 12 or 15 fps to match the low resolution.
- Display layer: none by default. CRT scanlines and glow belong to the Glitch, CRT and Y2K screen style.

## Build it

### Cycles route

Render the scene small with hard light (one sun, no bounce, Standard view transform) and dither in the post pass. That is the Cycles route and works today. EEVEE route (GPU machines, being built): surface-fixed dither puts the threshold pattern in the material as a UV-mapped texture and compares it with the shading through Shader to RGB (`ShaderNodeShaderToRGB`), a node only EEVEE has; in Cycles the dither stays a post pass.

### As a post pass over frames

1. Render or decode the source at the small size. Convert to linear luminance or keep colour.
2. Pre-adjust: contrast 1.2 to 1.5, optional unsharp mask radius 1.
3. Ordered dither to n levels per channel: tile the Bayer matrix over the frame, centre it on zero (`(M + 0.5) / 16 - 0.5` for 4x4), scale by a spread of 0.3 to 1.0 divided by n, add to the colour, then `floor(c * (n - 1) + 0.5) / (n - 1)`.
4. Map the result to the palette by nearest colour or by brightness rank.
5. Enlarge with nearest neighbour and encode. Do all of this with numpy and Pillow in one script; the Bayer matrix and the palette are the only inputs.
Error diffusion: Pillow's `Image.quantize(palette=..., dither=Image.Dither.FLOYDSTEINBERG)` for stills.

### In a shader

A fragment shader can generate its own source (a raymarched scene, noise, gradients) and dither it in the same pass: compute the Bayer value from `gl_FragCoord` with the recursive 2x2 formula, compare, and output one of the palette colours. Divide `gl_FragCoord` by the pixel scale and floor it, so cells are whole blocks. The op takes no textures, so it cannot dither a rendered clip today; use the post pass for that.
Halftone in a shader: rotate the coordinates by the screen angle, take `fract` of the coordinates divided by the cell size, measure the distance to the cell centre, and compare with `sqrt(1 - luminance) * 0.7`.

### ASCII and glyph cells

Values from one tutorial: one source pixel per 8 by 8 px cell (10 by 10 at most); quantise brightness to ten steps and use the step as the offset into a strip of ten glyphs ordered sparse to dense; a second pass finds edges (difference of Gaussians, then a Sobel filter for direction) and replaces edge cells with one of four line characters by angle. For loops, keep the pattern fixed to the screen and close the source animation, not the dither.
1. Build a ramp: draw each candidate character once, count its inked pixels, sort. Ten characters are enough (` .:-=+*#%@`); 70 gives smoother tone.
2. Downsample the source to the cell grid (for example 160 by 45 cells for 12 by 24 px cells at 1080p). Characters are about twice as tall as wide.
3. For each cell pick the character whose rank matches the brightness. Better: compute the gradient direction in the cell and use `/ \ | -` where an edge is strong.
4. Draw with canvas `fillText` in a page, or Pillow `ImageDraw.text`, in one tint or the cell's source colour, on near-black.
5. Motion: move the source under a fixed grid. Do not move the grid.

### On footage

`ffmpeg.run` can do it directly: scale down, then `palettegen` and `paletteuse` with `dither=bayer:bayer_scale=2`, then scale up with `flags=neighbor`.

### Grade and finish

- **View transform:** None; convert the source to linear luma before thresholding so tones are right.
- **Contrast:** Set before dithering: stretch the source to full range and raise mid contrast (gamma 0.8 to 0.9), because dither flattens tone.
- **Palette and saturation:** Two colours (ink and paper) or one colour per channel for CMYK halftone at screen angles 15, 75, 0 and 45 degrees.
- **Texture and order:** The pattern is the texture: Bayer 4×4 or 8×8, blue noise, or dots sized 4 to 8 px. Fix the pattern to the screen and keep it still, or step it on twos. No grain. Scale by whole numbers; encode losslessly or at high bitrate.
- **Measure:** Only the declared colours present; mean coverage tracks source luma (correlation at least 0.95); pattern cell size constant.
- **Apply with:** `glsl.render`, `sandbox.run`, `sandbox.run` with FFmpeg `paletteuse` (bayer dither), `media.transcode`.

### Sound

- **Palette:** Early computer sound: a single square-wave beeper, modem and dial tones, dot-matrix printer chatter, keyboard clacks, disk drive seeks, a terminal bell. Music, if any, is one or two square voices or a sparse cold synth line.
- **Tempo and rhythm:** 110 to 140 bpm for beeper music; otherwise no tempo, only machine rhythms.
- **Mix and effects:** One-bit character: hard-clip tones to square, crush to 4 to 8 bits, band-limit to 300 Hz to 5 kHz like a small speaker, mono. Keep it quiet and sparse so it stays charming. -16 LUFS.
- **Made with:** `sound.patch` (square oscillators, noise bursts), `sound.design`, `ffmpeg.run` (`highpass`, `lowpass`), a bit-crush step in `sandbox.run` (numpy), `mix.build`.

### Operations and skills used today

`sandbox.run` (numpy, Pillow, OpenCV), `glsl.render`, `ffmpeg.run` (palettegen, paletteuse), `image.pixel_clean`, `image.edit`, `web.capture`; library monospace and pixel fonts.

### Worked source

A first-test source for this style is in `examples/common/grid/dither-halftone-ascii-and-1-bit/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One gradient test picture reduced to 1 bit by ordered dither, with a report.",
  "style": "Dither, halftone, ASCII and 1-bit",
  "checks": [
    "exactly two colours in the output",
    "every 2 by 2 block is one colour",
    "the ramp reads as a ramp at arm's length"
  ],
  "op": "sandbox.run",
  "params": {
    "runtime": "python",
    "entry": "src/dither.py",
    "outputs": "declared",
    "paths": [
      "out/dither.png",
      "out/report.json"
    ]
  },
  "sources": [
    "src/look.md",
    "src/dither.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/dither.py`: draws a 256 by 256 test picture (a ramp and a disc) with Pillow, applies an 8 by 8 Bayer threshold, enlarges 2 times with nearest neighbour, and writes the colour count and block equality to the report.

**Pull.** `sandbox.run` with the recipe's parameters writes `out/dither.png`, `out/report.json`.
**Judge first.** read `out/report.json` for the two measured checks; `measure.visual` of the output, reduced, against the source ramp.
**Worked source.** `examples/common/grid/dither-halftone-ascii-and-1-bit/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

12 to 15 fps suits it; 24 or 30 works if the pattern is screen-fixed. Avoid slow gradients drifting over an ordered pattern at 30 fps (it shimmers); either step the motion or use blue noise. No motion blur.

## Production

This style follows the `game-art` production pipeline (lead skill `render-box-2d-sprite-tileset-and-ui-kit`). The stages below change in this style; the rest run as that pipeline says: `spec`, `test`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `concept` | Fix output grid, cell size and palette; lift flat source contrast so subject and ground separate, and tame harsh highlights. | `sandbox.run`, `image.palette_lock`, `measure.layout` | `image.palette_lock`: `image.palette_lock` reports only the palette colours |
| `sprites` | Run `image.dither`, `image.print_export` or a shader in `glsl.render`. | `image.dither`, `image.print_export`, `glsl.render`, `ffmpeg.run` | `blender.check`: closed meshes, applied scale and no missing textures |
| `animation` | Preview the busiest moment in motion and export a short test before the full sequence. | as the base stage | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `pack` | Scale by whole numbers with letterboxing and keep a high-quality intermediate before delivery (`media.transcode`). | `media.transcode`, `measure.visual`, `glsl.render`, `sandbox.run` | `measure.visual`: `measure.visual` of a static scene shows no changing pixels |

No stage of this pipeline takes: Tempo and rhythm: 110 to 140 bpm for beeper music; otherwise no tempo, only machine ... (`theme-tempo` in the studio pipeline); Palette: Early computer sound: a single square-wave beeper, modem and dial tones, ... (`score-sfx` in the studio pipeline); Mix and effects: One-bit character: hard-clip tones to square, crush to 4 to 8 bits, ... (`mix` in the studio pipeline).

## Loop

**Look brief.** Dither, halftone, ASCII and 1-bit adds these lines to `src/look.md`, each with a value: palette, pattern, scale, source, motion, display layer. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes dither, halftone, ascii and 1-bit look right"}`; `docs_list {q: "what goes wrong with dither, halftone, ascii and 1-bit"}`; `docs_list {q: "how do I check dither, halftone, ascii and 1-bit is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Unique colours per frame equal the palette size exactly; Pattern stability: on a static region, the difference between consecutive frames is zero; Cell size: the grid test (downscale by the factor and enlarge again equals the output). Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: unique colours per frame equal the palette size exactly · 2 the full palette, line and light on that still, check: pattern stability: on a static region, the difference between consecutive frames is zero · 3 motion at the look's own cadence (lookup), check: cell size: the grid test (downscale by the factor and enlarge again equals the output) · 4 texture, grade and finish (lookup), check: tone: the histogram of the pre-dither source uses the full range (5th percentile under 0.1, 95th over 0.9); every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Unique colours per frame equal the palette size exactly.
- Pattern stability: on a static region, the difference between consecutive frames is zero.
- Cell size: the grid test (downscale by the factor and enlarge again equals the output).
- Tone: the histogram of the pre-dither source uses the full range (5th percentile under 0.1, 95th over 0.9).
- ASCII: a snapshot read with tesseract is not required to match, but the cell count in each direction must equal the plan.

Common failures:
- Crawling noise from error diffusion in motion: switch to ordered or blue noise.
- Flat grey mush: the source lacks contrast. Raise contrast before dithering.
- Smoothed cells after video encoding: enlarge before encoding and use a high bitrate or lossless intermediate; 4:2:0 chroma blurs coloured single-pixel patterns, so keep cells 3 px or larger in the delivery file.

## Not available yet

- hitherdither: Bayer, cluster-dot and Yliluoma dithering to an arbitrary palette in Python.
- didder: a command line with many matrices and palettes, with strength control.
- multipass and textures for `glsl.render` (see the wgpu-shadertoy spec): lets a shader dither any rendered clip.
- living-ascii: a glyph-cell animation recipe to rebuild on the seek clock.
- libretro GLSL shader collection: individually licensed halftone and dot-matrix display shaders.
- For the ASCII and glyph cells sub-look: living-ascii, wgpu-shadertoy.
- For the Bitmap texture sub-look: didder.
- For the Halftone dots sub-look: wgpu-shadertoy.
- For the Ordered dither sub-look: didder, hitherdither.
- For the Risograph two-ink sub-look: hitherdither.
- For the grade: pillow-lut-tools; lutgen-rs.

Not verified for this page:

- Nothing was rendered. The 4:2:0 warning is general video knowledge, not measured on the image's encoder. The Blender surface-fixed method is from Eevee toon practice and was not tested.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: No tutorial read. Nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From iart-ai/web-animation-skills/skills/ascii-animation (MIT).**
- **What it teaches**:
  - Map luminance 0..1 to a character ordered by ink density: index = round(lum * (ramp length - 1)). A 10-step ramp is ` .:-=+*#%@`; a 70-step ramp exists for smooth tone. Invert (lum = 1 - lum) for dark characters on light ground.
  - Sample by drawing the source to a small off-screen canvas of cols x rows and reading its pixels; correct for the cell aspect (a monospace cell is taller than wide) or the picture stretches.
  - A `<pre>` with one string is fine to about 120x60 characters at 30 fps; per-character colour, larger grids or 60 fps need canvas `fillText` at x*cellW, y*cellH.
  - `white-space:pre; font-family:monospace; line-height:1` on the `<pre>`.
  - Drive frames from an injected time and seed all randomness, so a frame is reproducible; a `?t=N` address renders exactly one frame.
- **Agent loop**: write source, render (`web.capture`), judge by stills.
- **Does not transfer**: Terminal escape-code output (no terminal in our routes). Their image-to-ASCII Node script: ours is a page or `sandbox.run`.

**From 0xSero/ascii-art (MIT).**
- **What it teaches**:
  - A dot-art look with only three values: flat charcoal ground `#161616` (never black, no gradient), a bright large dot `#f2f2f0` (radius about 6.5) and a dim small dot `#70706e` (radius about 2.9, nudged 7 px down).
  - One accent (crimson `#dc143c`), rare, and only on things that move.
  - From a photo: resize so the subject spans 45 to 55 rows, threshold into bright, dim and empty, and save a plain text map (`#`, `.`, space) that can be edited by hand before animating.
  - Seamless loops: choose LOOP of 6 to 10 s; every periodic term is `sin(2*pi*k*t/LOOP + phase)` with integer k; each particle has a phase and an integer cycle count c, age = (c*t/LOOP + phase) mod 1, and position, alpha and size come from age.
  - An intro uses absolute time; the loop uses t = (time - INTRO) mod LOOP.
- **Agent loop**: define the look (three values and one accent), write source, judge (loop closes: first and last frame equal).
- **Does not transfer**: Their scripts are not run; the text-map step maps to `image.convert` or `sandbox.run`, the page to `web.capture`.

## Sources

- https://en.wikipedia.org/wiki/Ordered_dithering , https://github.com/makew0rld/didder , https://github.com/hbldh/hitherdither , https://github.com/yusen-dev/living-ascii
- https://www.reddit.com/r/creativecoding/comments/1s6q1sa/ and https://www.reddit.com/r/creativecoding/comments/1xmq077/
- ASCII and glyph cells: https://www.youtube.com/watch?v=gg40RWiaHRY
- ASCII and glyph cells: https://www.youtube.com/watch?v=55iwMYv8tGI
- Bitmap texture: https://www.youtube.com/watch?v=q2bRIH1x6J4
- Bitmap texture: https://www.youtube.com/watch?v=u6LAEO0fhLs
- Halftone dots: https://www.youtube.com/watch?v=2YYs09Ok4TU
- Halftone dots: https://www.youtube.com/watch?v=JucqbjzLcFQ
- Ordered dither: https://www.youtube.com/watch?v=3XlO5J7XorI
- Ordered dither: https://www.youtube.com/watch?v=IviNO7iICTM
- Risograph two-ink: https://www.youtube.com/watch?v=CRlq4ykaJmA
- Risograph two-ink: https://www.youtube.com/watch?v=2YYs09Ok4TU
- Sound: https://en.wikipedia.org/wiki/PC_speaker
- **Practice restated from** https://github.com/iart-ai/web-animation-skills (MIT)
- **Practice restated from** https://github.com/0xSero/ascii-art (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/dither.py`) once · search: "Dither, halftone, ASCII and 1-bit", "dithering", "world.render.json"
2. **Fix the look** (write palette, pattern, scale, source, motion, display layer to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Unique colours per frame equal the palette size exactly · search: "dither effect", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Ordered dither", "Halftone dots"
4. **Lay out the assembly** (split `src/dither.py` into three fenced blocks, one per part, a blank line above and below each fence, each a pass-through) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "merged by lines"
5. **Build source** on its own branch (its block of `src/dither.py`: the source picture and its tone curve (top block); rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.pixel_clean` · world `world_branch`, `world_change` · check: Pattern stability: on a static region, the difference between consecutive frames is zero · search: "dither source"
6. **Build pattern** on its own branch (its block of `src/dither.py`: the dither or dot pattern (middle block); rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.pixel_clean` · world `world_branch`, `world_change` · check: Pattern stability: on a static region, the difference between consecutive frames is zero · search: "dither pattern"
7. **Build report** on its own branch (its block of `src/dither.py`: the measures written to the report (last block); rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.pixel_clean` · world `world_branch`, `world_change` · check: Pattern stability: on a static region, the difference between consecutive frames is zero · search: "dither report"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.edit`, `ffmpeg.run` · world `world_change` · check: every item under Checks, legible text included · search: "Dither, halftone, ASCII and 1-bit grade", "Dither, halftone, ASCII and 1-bit sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`source` builds its block of `src/dither.py`; `pattern` builds its block of `src/dither.py`; `report` builds its block of `src/dither.py` · merge order: source, then pattern, then report; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: each block sits between comment fences with a blank line around it, so line merges never touch; a clash is `take_ours` or `take_theirs` by the report's level count. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Ordered dither sub-look's values into `src/look.md`, take-b the Halftone dots values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
