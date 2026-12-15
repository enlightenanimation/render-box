---
name: pixel-art
title: Pixel art
description: Pictures drawn on a small grid where every pixel is placed on purpose, shown enlarged by whole numbers.
aliases: pixelart, pixel graphics, 8-bit, 8 bit style, 16-bit, sprite art, retro game art, pixel animation, game boy style, nes style, snes style, pixel scenery, 像素风, 像素画
not: Patterns of dots that stand for tone belong to Dither, halftone, ASCII and 1-bit; blocky 3D belongs to Low poly, voxel and PS1 retro.
---

# Pixel art

Pictures drawn on a small grid where every pixel is placed on purpose, shown enlarged by whole numbers. It is the largest style in game asset stores and has a community that judges craft closely.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **1-bit pixel.** Two colours only; shade by pattern fills; 1 px outlines. Also called 1-bit, black and white pixel art. Differs by: Two colours; any tint pair; Tone by pattern fills (25, 50, 75%) and by line density; 1 px outlines; highlights by removing pixels; Canvas 128 to 320 px wide; Animation by redrawing silhouettes, 4 to 8 fps. Route: `sandbox.run` (Pillow). Tell it apart by: Colour count equals 2; No isolated single pixels outside pattern areas (noise check); Against Ordered dither: hand-placed patterns, not a threshold of a picture.
- **16-bit detailed.** Sprites 32 to 64 px, 16 to 32 colours with hue-shifted ramps, selective outlines, sub-pixel animation by colour change. Also called snes style, hi-bit, modern pixel art. Differs by: Sprites 32 to 64 px; screen 320 by 224 or 384 by 216; 16 to 32 colours in hue-shifted ramps of 4 to 5 steps; Selective outlines (darker shade of the fill, not black); Sub-pixel animation by shifting colours, 6 to 8 frames at 12 fps; Dither only in large gradients. Route: `sandbox.run` or `blender.render` > `image.pixel_clean`; From 3D: Cycles route (today) at true size with filter size 0.01; EEVEE route (GPU machines, being built) with `scene.eevee.taa_render_samples = 1`; both end in `image.pixel_clean`. Tell it apart by: Colour count 32 or fewer; Ramps shift hue by 10 to 20 degrees end to end; Against Console 8-bit: more than 4 colours in a cell.
- **3D rendered to pixels.** A 3D scene rendered small with toon ramps, then locked to a palette; smooth rotation becomes stepped at 8 to 12 fps. Also called 3d to pixel art, pixelated 3d. Differs by: Render at the true size (for example 128 by 128), filter size 0.01 px; Toon ramps of 3 steps; no soft shadows; Lock to a palette of 16 to 32 with `image.pixel_clean` `convert`, all frames in one call; Animate on threes or fours (8 to 12 fps); Rotation in steps of 45 degrees for sprites. Route: `blender.render` > `image.pixel_clean`; Cycles route (today): diffuse ramps, one sun, no bounces. EEVEE route (GPU machines, being built): `BLENDER_EEVEE`, `scene.eevee.taa_render_samples = 1`, Shader to RGB (`ShaderNodeShaderToRGB`, EEVEE only) into a constant colour ramp. Tell it apart by: Colour count at or below the palette size on every frame; No partial alpha; Against 16-bit detailed: forms are consistent in 3D; no hand clusters.
- **Console 8-bit.** Cells of 8 or 16 px, 3 colours plus transparent per sprite, total palette near 54, black outlines optional. Also called nes style, 8-bit. Differs by: Tiles 8 or 16 px; sprites 16 by 16 or 16 by 32; 3 colours plus transparent per sprite; whole screen from a fixed 54-colour master palette (choose one from Lospec and cite it); No rotation or scaling; flips only; Animation 2 to 4 frames at 8 to 12 fps; Screen 256 by 240. Route: `sandbox.run` (Pillow) > `image.sheet`. Tell it apart by: Colours per 16 px cell are 4 or fewer; Whole-number enlargement; Against 16-bit: no ramps longer than 3 steps.
- **Handheld 4-tone.** Exactly 4 greens or greys, 160 by 144 screen, 8 px tiles. Also called gameboy style, 4 colour. Differs by: Exactly 4 colours, darkest to lightest; Screen 160 by 144, tiles 8 px; Shading by pattern, outlines in the darkest tone; Animation 2 to 4 frames; Enlarge 6 times for 960 by 864. Route: `sandbox.run` (Pillow). Tell it apart by: Colour count equals 4; Screen size is a multiple of 160 by 144; Against 1-bit pixel: two mid tones exist.
- **Isometric pixel.** 2 to 1 lines (two pixels across, one up), 64 by 32 tiles, light from top left. Also called iso pixel art, pixel dioramas. Differs by: Lines step 2 px across for 1 px up (26.565 degrees); Tile 64 by 32 px; cube 64 by 64; Light from top left: top lightest, left mid, right darkest; Outlines 1 px, lighter on inner edges; From Blender: orthographic camera rotated 60 degrees on X and 45 on Z. Route: `blender.render` (orthographic) > `image.pixel_clean`, or `sandbox.run`; From 3D: Cycles route (today) with orthographic camera and filter size 0.01; EEVEE route (GPU machines, being built) with one sample; then `image.pixel_clean` `convert`. Tell it apart by: Edge slope is exactly 2 to 1; Tiles repeat without seams on a 3 by 3 test; Against Pixel scenery: no horizon, fixed projection.
- **Pixel scenery loop.** Canvas 320 by 180 or 480 by 270, 24 to 32 colours, a few moving pixels (water, lights, weather), seamless loop. Also called pixel landscape gif, lofi pixel background. Differs by: Canvas 320 by 180 or 480 by 270; 24 to 32 colours; 3 to 5 parallax layers; Moving parts: water shimmer by palette cycling, 2 to 4 frame lights, slow clouds at 1 px every 4 to 8 frames; Loop 4 to 8 s at 12 fps; Enlarge 4 or 6 times. Route: `sandbox.run` or `web.capture` > `image.pixel_clean` > `media.transcode`. Tell it apart by: Loop seam is exact (first frame equals the frame after the last); Under 10% of pixels change between frames; Against Isometric pixel: has a horizon and depth layers.

## What makes it read

1. One pixel size everywhere. A sprite scaled 2x beside one scaled 3x breaks the look at once.
2. Whole-number enlargement with nearest-neighbour only; no smoothing, no sub-pixel positions.
3. A fixed palette chosen first (4, 8, 16 or 32 colours) and never left.
4. Ramps shift hue: shadows move towards blue or purple, lights towards yellow, 2 to 4 steps per material.
5. Outlines are 1 px and darker than the fill they surround, not pure black; lines have no doubled corner pixels.
6. No partial transparency and no blur. Alpha is 0 or 255.
7. Curves step in regular runs (for example 3, 2, 1, 1, 2, 3), with no stray single pixels.
8. Movement is by whole pixels at 8 to 12 poses a second.

## Define the look first

- Canvas: default 320 by 180 for 16:9 scenes (enlarged 6x to 1920 by 1080), 180 by 320 for 9:16; sprites 16, 32, 48 or 64 px. For a smaller delivery keep the enlargement a whole number and the canvas at least 160 by 90 (3x for 480 by 270): at 6x a 480 by 270 frame leaves 80 by 45 pixels and its text overlaps.
- Palette: default 16 colours. Write the hex list in `palette.json`; pass it to `image.pixel_clean` as `palette`.
- Line: 1 px selective outline (dark outside, lighter where a lit edge meets the ground).
- Light: one direction, top-left by default; 3 ramp steps.
- Camera: fixed, or scrolling by whole pixels; no rotation or zoom other than integer steps.
- Motion: default 4 to 8 frames per cycle at 10 fps.
- Texture: dither patterns only (checker and 25% patterns) in at most two places.

## Build it

### Cycles route

Cycles route (works today, any machine): model simply, use an orthographic camera, set resolution to the true pixel size (for example 64 by 64 per sprite or 320 by 180), filter size 0.01 px (`scene.render.filter_size`), 16 to 32 samples with denoising off, view transform Standard (`scene.view_settings.view_transform = "Standard"`), emission or diffuse materials with constant colour ramps of 3 steps, one sun and no bounces. Render each direction by rotating the object in 45 degree steps. Then lock to the palette with `image.pixel_clean` `convert`, all frames in one call.

EEVEE route (GPU machines, being built): the same scene with engine `BLENDER_EEVEE`, `scene.eevee.taa_render_samples = 1` so edges are not smoothed, shadows off on the light or soft shadows disabled, and toon ramps through Shader to RGB (`ShaderNodeShaderToRGB`, an EEVEE-only node). It is faster for many small frames; the result still goes through `image.pixel_clean`.

### Drawn by code

1. In a Python script with Pillow, create an `Image.new("P", (w, h))` with the palette attached, and draw with rectangles, 1 px lines and `putpixel`. Draw at 1x.
2. Draw in passes: silhouette in one colour, then inner shapes, then shadow ramp, then highlights, then the outline.
3. Save 1x PNG frames. Enlarge with `image.edit` nearest neighbour, or `ffmpeg.run` with `scale=iw*6:ih*6:flags=neighbor`.
4. Encode with `media.transcode`; for GIF keep the palette. Set the output rate to the film rate and repeat each pose (for example each pose held 3 frames at 30 fps).

### In a page

Draw on a canvas sized to the true resolution, with CSS `image-rendering: pixelated` and a width that is a whole multiple. Set `ctx.imageSmoothingEnabled = false`. Round every position with `Math.round`. Scroll parallax layers at speeds that are whole pixels per pose.

### From a picture or a model's output

`mode: recover` for pictures that already look like pixel art but sit on an uneven grid (it finds the grid and returns 1x with one colour a cell). `mode: convert` with `cells` (columns, default 64) and `palette` for any other picture. Send all frames of an animation in one call so they share grid and palette.

### On footage

Scale down to the true size with area averaging, run `image.pixel_clean` `convert` over the frames in one call, and enlarge with nearest neighbour. Drop to 12 fps first.

### Grade and finish

- **View transform:** None. Colours are palette indices shown as sRGB.
- **Contrast:** From the palette ramps: 3 to 5 steps per material.
- **Palette and saturation:** A fixed palette (4, 16 or 32 colours). Hue-shift ramps: lighter steps move toward yellow and lose a little saturation; darker steps move toward blue or purple. Never shade by overlaying black or white.
- **Texture and order:** None in the art. Integer scaling with nearest neighbour only. An optional CRT pass is a separate, declared effect. No blur, grain or bloom that creates off-palette colours.
- **Measure:** Unique colours equal the palette count; every pixel block the same whole-number size; no off-grid pixels.
- **Apply with:** `image.pixel_clean`, `web.capture` (image-rendering: pixelated), `sandbox.run` (`scale=flags=neighbor`), lossless or high-bitrate encode.

### Sound

- **Palette:** Pick one console and obey its channel count. NES-like: two pulse waves (duty 12.5, 25 or 50 percent), one triangle for bass, one noise channel for drums. C64-like: three voices with envelope and filter sweep. Genesis-like: six FM voices. Effects are short pitch sweeps or noise bursts.
- **Tempo and rhythm:** 120 to 180 bpm, note lengths quantised to video frames. No chords on one voice: cycle three notes every frame or two.
- **Mix and effects:** No reverb, mono or hard left and right. Optional 8-bit crush and 32 kHz low-pass. Emulated tones lack hardware noise; in a mix nobody hears the difference. Loud and flat, -14 LUFS.
- **Made with:** `music.midi` limited to the console's monophonic tracks, `sound.patch` oscillators (pulse, triangle, noise), a bit-crush step in `sandbox.run` (numpy: round samples to 8 bits, hold every nth sample); Surge XT for the FM variant.

### Operations and skills used today

`image.pixel_clean`, `image.edit`, `image.sheet`, `image.convert`, `sandbox.run` (Pillow), `web.capture`, `ffmpeg.run`, `media.transcode`, `blender.render`; three pixel fonts in the library (Coral Pixels, Geist Pixel, Rubik Pixels).

### Worked source

A first-test source for this style is in `examples/common/grid/pixel-art/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One 32 px sprite in eight colours, enlarged 16 times, with a report.",
  "style": "Pixel art",
  "checks": [
    "at most eight colours",
    "the 512 px picture equals the 32 px one enlarged by exactly 16",
    "alpha is only 0 or 255"
  ],
  "op": "sandbox.run",
  "params": {
    "runtime": "python",
    "entry": "src/sprite.py",
    "outputs": "declared",
    "paths": [
      "out/sprite_32.png",
      "out/sprite_512.png",
      "out/report.json"
    ]
  },
  "sources": [
    "src/look.md",
    "src/sprite.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/sprite.py`: draws a 32 by 32 sprite pixel by pixel with Pillow from a fixed eight-colour palette, with a 1 px dark outline and light from the upper left, enlarges it by 16 with nearest neighbour, and writes colour count, block equality and alpha values to the report.

**Pull.** `sandbox.run` with the recipe's parameters writes `out/sprite_32.png`, `out/sprite_512.png`, `out/report.json`.
**Judge first.** read `out/report.json`; `image.pixel_clean` is for cleaning generated art, not needed here.
**Worked source.** `examples/common/grid/pixel-art/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

Poses at 8 to 12 a second, held 2 to 4 film frames each. Walk cycle: two contact poses, a down pose after each, a passing pose and an up pose, mirrored to make 8 frames; arms swing opposite the legs; the head moves up and down 1 px; the far leg and arm are one ramp step darker. Idle: 4 to 6 frames with a 1 px breathe. Squash 1 px on landings. Effects (hits, dust, sparks) are 4 to 6 frames of stepped shapes that shrink. Screen shake is 1 or 2 px for 3 to 5 frames.

## Production

This style follows the `game-art` production pipeline (lead skill `render-box-2d-sprite-tileset-and-ui-kit`). The stages below change in this style; the rest run as that pipeline says: `spec`, `test`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `concept` | Choose a palette first: ramps with a set number of swatches and a hue shift per step. | `image.palette_lock`, `image.pixel_clean`, `measure.layout`, `sandbox.run` | `image.palette_lock`: `image.palette_lock` reports zero off-palette pixels at native size |
| `sprites` | Size sprites from the tile unit, for example one tile wide by two tall. | `blender.render`, `image.pixel_clean` | `blender.check`: closed meshes, applied scale and no missing textures |
| `animation` | Animate with few frames (a 4-frame walk, 8-frame run), reusing poses, then build sheets with `sprite.flipbook`. | `sprite.flipbook` | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `pack` | View transform: None. Colours are palette indices shown as sRGB. | `media.verify`, `image.pixel_clean`, `web.capture`, `sandbox.run` | `media.verify`: `media.verify` reports integer-multiple dimensions |

No stage of this pipeline takes: Tempo and rhythm: 120 to 180 bpm, note lengths quantised to video frames. (`theme-tempo` in the studio pipeline); Palette: Pick one console and obey its channel count. NES-like: two pulse waves (duty ... (`score-sfx` in the studio pipeline); Mix and effects: No reverb, mono or hard left and right. Optional 8-bit crush and 32 kHz ... (`mix` in the studio pipeline).

## Loop

**Look brief.** Pixel art adds these lines to `src/look.md`, each with a value: canvas, palette, line, light, camera, motion, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes pixel art look right"}`; `docs_list {q: "what goes wrong with pixel art"}`; `docs_list {q: "how do I check pixel art is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Colour count: every frame's unique colours are a subset of `palette.json` (Pillow `getcolors`); Grid: downscale the enlarged output by the factor with nearest neighbour and enlarge again; it must equal the output exactly; Alpha: only 0 and 255 present. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: colour count: every frame's unique colours are a subset of `palette.json` (Pillow `getcolors`) · 2 the full palette, line and light on that still, check: grid: downscale the enlarged output by the factor with nearest neighbour and enlarge again; it must equal the output exactly · 3 motion at the look's own cadence (lookup), check: alpha: only 0 and 255 present · 4 texture, grade and finish (lookup), check: loop: the first frame equals the frame after the last pose; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: type in a palette colour 3:1 from the ground, each font pixel at least 2 screen pixels.
- Colour count: every frame's unique colours are a subset of `palette.json` (Pillow `getcolors`).
- Grid: downscale the enlarged output by the factor with nearest neighbour and enlarge again; it must equal the output exactly.
- Alpha: only 0 and 255 present.
- Loop: the first frame equals the frame after the last pose.
- Anchor: the feet-centre pixel column is the same in every frame of a cycle.

Common failures:
- Mixed pixel sizes after compositing: compose everything at 1x, enlarge once at the end.
- Smoothed edges from a resize or a video scale: force nearest neighbour at every step and check the grid test.
- Banding and pillow shading (rings of darker colour following the outline): light from one direction and shade by form.

## Not available yet

- LiliPixel V1: a 1 GB model that draws native 16, 32 and 64 px sprites from a prompt.
- free-tex-packer-core: packs frames into an atlas with engine data.
- pixelfx: code-made effect animations (hits, fire, magic).
- hitherdither and didder: ordered dithering to a palette.
- Super Pyxelate: a second image-to-pixel converter for comparison.
- Sprite Sheet Maker (Blender extension): turnaround renders to a sheet.
- LibreSprite or Pixelorama command lines: read and write `.ase` and layered sprite files.
- For the 1-bit pixel sub-look: didder.
- For the 16-bit detailed sub-look: free-tex-packer-core, pixelfx.
- For the 3D rendered to pixels sub-look: Super Pyxelate, Sprite Sheet Maker (Blender extension).
- For the Console 8-bit sub-look: free-tex-packer-core, LiliPixel V1.
- For the Handheld 4-tone sub-look: hitherdither.
- For the Isometric pixel sub-look: Sprite Sheet Maker (Blender extension), free-tex-packer-core.
- For the Pixel scenery loop sub-look: pixelfx.
- For the grade: lutgen-rs for palette mapping.

Not verified for this page:

- Nothing was rendered. The Blender property names and ranges were confirmed in Blender's source; whether 0.01 px gives hard pixel edges on the image is still for a render to show. Reddit's r/PixelArt is openly hostile to generated work, so anything published there as made by a model will be judged harshly; this is a reading of the top posts, not a measurement.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: values come from tutorials for other tools; nothing was rendered.
- Sound: tutorial transcript. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From Gamezxz/pixel-art-studio (MIT).**
- **What it teaches**:
  - The model draws every pixel through a small sprite API rather than asking an image model: canvas with a palette that snaps colours, layers and frames, primitives (pixel, line, rect, pixel-perfect circle, polygon, fill).
  - Pixel-art operations worth having as named steps: outline (outside or inside), mirror, shift with wrap, colour replace, dither a box between two colours by a pattern, hue-shifted colour ramp of n steps from a base.
  - Clean-up of generated or messy art: harden alpha by threshold, despeckle by minimum cluster, merge near-duplicate colours, remove halo, quantise to n colours or to a named palette.
  - The LOOK step is explicit after each pass: an enlarged preview with grid, a zoom of a region, and a silhouette-only picture (a sprite must read in silhouette).
  - Animation by frames with per-frame durations and named tags (idle, walk) with a direction; export a sheet with layout, scale and padding plus a JSON for engines.
  - Studying a reference writes a zoom, a swatch, a silhouette and a colour report.
- **Agent loop**: define the look (palette and light direction first), write source, render a preview, judge (silhouette and zoom), iterate.
- **Does not transfer**: Their Python module is not installed. Mapping: drawing in `sandbox.run` with Pillow, clean-up to `image.pixel_clean` (params `frames`, `mode` recover or convert, `colors` 2 to 256, `palette`, `cells`), sheet to `image.sheet`; silhouette and zoom previews are two more `image.convert` stills.

**From diivi/aseprite-mcp, README (MIT for the server; Aseprite itself is not open source).**
- **What it teaches**:
  - The tool list is a full pixel workflow as others taught it to a model: plan the palette first (a colour ramp per material, or a preset such as gameboy, pico8, c64, cga, dawnbringer16 or 32, 4-grey, monochrome); draw coarse to fine (silhouette by rectangles, ellipses and fills, then rows of pixels); look after every pass (a view tool returns the picture, with a region to zoom); count colours and lint for stray pixels; shade by hue-shifted layers, dither gradients and an outline; animate by propagating cels then tweening or oscillating positions; compare frames.
  - Text is not in the editor's script API: glyphs are rasterised outside from a bitmap sheet font or a TrueType file and composited, with nine anchors plus baseline anchors.
  - Export pitfall: format follows an explicit format field, not the file extension.
- **Agent loop**: the same loop as the entry above: look, write, render, judge; the lint and colour-count tools are judge steps.
- **Does not transfer**: Aseprite is not open source, so nothing routes through it; Pixelorama (MIT) or Pillow in `sandbox.run` carry the same steps.

**From nexu-io/open-design/design-templates/sprite-animation (Apache-2.0).**
- **What it teaches**:
  - A pixel-style explainer slide in one HTML file with no script: cream ground (`#f5efe2`), a small mono top bar (title slug left, progress and a REC stamp right), a large display headline, a ticking timeline ribbon.
  - Sprites are drawn in CSS as a `box-shadow` pixel grid; at least three independent looping animations, for example a subject bobbing 4 px over 1.6 s.
  - All motion is `@keyframes` with `infinite`.
- **Agent loop**: write source; a cheap route for a pixel look inside an explainer.
- **Does not transfer**: Infinite CSS loops are not seekable by time: for `web.capture` rebuild the loops on the page timeline. Progress dots in the top bar are interface chrome: drop them in films.

**From danielwh2/sprite-stacking: sprite-stacking (MIT).**
- **What it teaches**: Sprite stacking: a pixel object that turns in fake 3D, which our pixel sheet does not cover.
  - The object is one horizontal strip of flat top-down slices, ground slice on the left, roof on the right. Draw them bottom to top, every slice rotated by the same angle, squashed vertically for the camera pitch, and lifted 1 px a slice.
  - Source: a four-view sheet in one row (top, side, front, back) on flat white with clear gaps and one scale. Top looks straight down with the front pointing down; side has the front pointing left. With no image tool, draw the views in code at native size with a 1 px dark outline, enlarge 8 times with nearest neighbour, and leave at least 40 px between views.
  - Density by closest shot, not by output size: chunky 15 to 20 slices (about 25 x 48 px, shown at 8 to 10 times); detailed 26 to 44 slices; for 1080p video 36 to 56 slices shown at 4 to 6 times, integer scale only; a hero with opening parts is split into sub-stacks with hinges.
  - The slicer keeps a voxel only where every view covers it, so a round part needs a pixel circle in the top view and an irregular plan needs its real outline there; the slice count equals the side view's native height, outline included.
  - Draw the part that does the action (a hinge, a nozzle lip, a wheel's contact patch) before adding detail elsewhere.
- **Operations**: `sandbox.run` (slice and composite the frames), `web.capture` (a canvas renderer), `image.sheet` (eight angles side by side), `ffmpeg.run` with `scale` and nearest-neighbour flags for the enlargement.
- **Agent loop**: define the look (the tier), write source (the strip), render, judge (never ship a stack not rendered at eight angles).
- **Does not transfer**: the skill's own scripts were not read; rebuild the slicer from the rule above.

## Sources

- https://www.youtube.com/watch?v=7T6yOk5n-zk (walk cycle tutorial, transcript read)
- https://www.derekyu.com/makegames/pixelart.html , https://lospec.com/palette-list
- https://www.reddit.com/r/PixelArt/top/?t=year
- 1-bit pixel: https://www.youtube.com/watch?v=0BZwEoj50uw
- 1-bit pixel: https://www.youtube.com/watch?v=RYegmXyKoWQ
- 16-bit detailed: https://www.youtube.com/watch?v=LfTiws-0Vss
- 16-bit detailed: https://www.youtube.com/watch?v=7T6yOk5n-zk
- 3D rendered to pixels: https://www.youtube.com/watch?v=vzIVn3G1Z2U
- 3D rendered to pixels: https://www.youtube.com/watch?v=AH6_oZwSwh8
- Console 8-bit: https://lospec.com/palette-list
- Console 8-bit: https://www.youtube.com/watch?v=LfTiws-0Vss
- Handheld 4-tone: https://www.youtube.com/watch?v=mNGnQMPUFxw
- Handheld 4-tone: https://lospec.com/palette-list
- Isometric pixel: https://www.reddit.com/r/blender/comments/1rylkw1/
- Isometric pixel: https://www.youtube.com/watch?v=OqwQBWEzcxU
- Pixel scenery loop: https://www.youtube.com/watch?v=7T6yOk5n-zk
- Pixel scenery loop: https://www.youtube.com/watch?v=BgPYNyIJ4s8
- Grade: https://www.youtube.com/watch?v=PNtMAxYaGyg
- Sound: https://www.youtube.com/watch?v=hhjUnhxJUFQ
- **Practice restated from** https://github.com/Gamezxz/pixel-art-studio (MIT)
- **Practice restated from** https://github.com/diivi/aseprite-mcp (MIT)
- **Practice restated from** https://github.com/nexu-io/open-design (Apache-2.0)
- **Practice restated from** https://github.com/danielwh2/sprite-stacking (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/sprite.py`) once · search: "Pixel art", "pixelart", "world.render.json"
2. **Fix the look** (write canvas, palette, line, light, camera, motion, texture to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Colour count: every frame's unique colours are a subset of `palette.json` (Pillow `getcolors`) · search: "pixel graphics", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "16-bit detailed", "Console 8-bit"
4. **Lay out the assembly** (split `src/sprite.py` into three fenced blocks, one per part, a blank line above and below each fence, each a pass-through) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "merged by lines"
5. **Build silhouette** on its own branch (its block of `src/sprite.py`: the silhouette block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.pixel_clean` · world `world_branch`, `world_change` · check: Grid: downscale the enlarged output by the factor with nearest neighbour and enlarge again; it must equal the output exactly · search: "pixel art silhouette"
6. **Build shade** on its own branch (its block of `src/sprite.py`: the ramp and shading block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.pixel_clean` · world `world_branch`, `world_change` · check: Grid: downscale the enlarged output by the factor with nearest neighbour and enlarge again; it must equal the output exactly · search: "pixel art shade"
7. **Build outline** on its own branch (its block of `src/sprite.py`: the outline block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.pixel_clean` · world `world_branch`, `world_change` · check: Grid: downscale the enlarged output by the factor with nearest neighbour and enlarge again; it must equal the output exactly · search: "pixel art outline"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.sheet`, `media.transcode` · world `world_change` · check: every item under Checks, legible text included · search: "Pixel art grade", "Pixel art sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`silhouette` builds its block of `src/sprite.py`; `shade` builds its block of `src/sprite.py`; `outline` builds its block of `src/sprite.py` · merge order: silhouette, then shade, then outline, the order the passes draw; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: the palette is trunk's `palette.json` and no branch writes it; each block sits between comment fences; a clash is `take_ours` or `take_theirs` by the colour-count check. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the 16-bit detailed sub-look's values into `src/look.md`, take-b the Console 8-bit values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
