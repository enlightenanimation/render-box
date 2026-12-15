---
name: retro-80s-and-90s-broadcast
title: Retro 80s and 90s broadcast
description: The designed graphics of 1980s and 1990s television and home video: neon grids and sunsets, chrome and gradient type, flying logos, bold geometric patterns, 16-bit palettes and chunky lower thirds, finished with a light tape layer.
aliases: synthwave, outrun, retrowave, 80s style, 90s style, eighties tv graphics, nineties tv graphics, retro tv ident, chrome text, neon grid, memphis pattern, vhs intro, old news graphics, public access tv, 16-bit title screen, 复古电视包装, 八十年代风格, infomercial, old tv commercial, 80s commercial, 90s commercial, retro commercial, eighties, nineties
not: The broken or curved screen itself (scan lines, datamosh, glitch bursts) belongs to Glitch, CRT and Y2K screen; photochemical film grain and archive damage belong to Analog film and archive; strict sprite work belongs to Pixel art.
---

# Retro 80s and 90s broadcast

The designed graphics of 1980s and 1990s television and home video. This page is about what the designers of the time drew (grids, chrome type, flying logos, patterns, lower thirds) and the limits of their machines; the tape and tube artefacts are a thin last layer, taken from the Glitch, CRT and Y2K screen page.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Synthwave sunset and grid.** A magenta to orange sun cut by horizontal bands, a perspective wire grid scrolling toward the camera, purple sky, palm or mountain silhouettes. Differs by: palette of magenta, cyan, orange and deep purple; grid line width 2 to 3 px with glow; horizon at 40 to 50 percent of frame height; grid speed locked to the beat. Route: `glsl.render` (one shader) or `web.capture`; in 3D an emission grid on a plane. Tell it apart by: the sun bands and the moving grid.
- **Network ident with chrome type.** A 3D logo in polished metal flying in on a smooth path, light sweeping across it, star field or gradient backdrop, a held end frame. Differs by: extruded bevelled type, sharp horizon reflection (blue above, brown below), one glint that travels left to right in 12 to 20 frames, 3 to 5 second length. Route: Cycles or EEVEE with a painted two-tone environment. Tell it apart by: the reflection has a hard horizon line.
- **Cable news and information channel.** Thick lower thirds with gradient bars and a drop shadow, a serif or condensed sans headline in capitals, a spinning globe or map, a clock and ticker. Differs by: 4:3 safe layout, bars 12 to 16 percent of frame height, two-colour gradients (navy to royal blue, red accents), 2 px white keylines. Route: `web.capture` with an alpha output for overlays. Tell it apart by: everything sits inside the 4:3 title-safe box.
- **Memphis pattern and teen-show opener.** Squiggles, triangles, dots and zigzags scattered on pastel or bright grounds, hand-cut photo frames, bouncing type. Differs by: 5 or 6 flat colours (teal, hot pink, yellow, purple, black), shapes at random rotations with black outlines of 3 to 4 px, stepped motion on twos, wipes shaped like the pattern. Route: `svg.render` for stills, `web.capture` for motion. Tell it apart by: no gradients and no chrome.
- **16-bit console title and attract screen.** A logo with a metallic gradient and a thick outline over parallax scrolling layers, a blinking "press start" line, a palette of at most 64 colours. Differs by: base resolution 320 by 224 or 256 by 224 scaled by a whole number, dithered gradients, colour cycling for water and light, 60 fps scroll. Route: `web.capture` on a small canvas with `image-rendering: pixelated`, cleaned with `image.pixel_clean`. Tell it apart by: hard pixels and cycling colours.
- **Early computer graphics showcase.** Chrome spheres over a checker floor, glass shapes, a flying camera, hard ray-traced reflections and shadows, no texture detail. Differs by: primitives only, mirror materials (metallic 1, roughness 0), checker in two saturated colours, one hard light, gradient sky. Route: Cycles (`blender.render`), where the hard reflections are native. Tell it apart by: perfect mirrors and no dirt anywhere.
- **Home-video and local-ad title card.** Plain block or script type on a blue or gradient ground, a rainbow stripe or starburst, a phone number, a date stamp in a corner. Differs by: one camcorder font size, system colours (pure blue, yellow, white), no animation beyond a fade or a wipe, heavier tape layer than the page default. Route: `web.capture` then the tape layer. Tell it apart by: it looks made with one button on a titler.

## What makes it read

1. The frame is laid out for 4:3 even inside a wide or vertical delivery: key content sits in a centred 4:3 title-safe box (80 percent of that box's width and height).
2. Colour comes from a short list: 4 to 6 saturated hues per piece, chosen by era (neon magenta, cyan and purple for the 80s; teal, purple, hot pink and yellow for the early 90s; navy, red and gold for news).
3. Gradients are simple and visible: two or three stops, straight or radial, often banded into 8 to 16 steps.
4. Type is big, capitalised and decorated: chrome or gradient fill, an outline of 3 to 6 px, a hard drop shadow offset down and right, wide tracking.
5. Geometry is primitive: grids, triangles, circles, stripes, stars, spheres. Nothing organic, no photographic texture.
6. Motion is mechanical: flying logos on smooth arcs, spins about one axis, wipes and slides. No handheld camera, no depth-of-field blur.
7. Glow is on lines and type only, 1 to 2 percent of frame width.
8. The tape layer is light: chroma softened by 2 to 3 px, 3 to 5 percent noise, blacks lifted to 4 to 6 percent. Text stays readable on every frame.

## Define the look first

- **Year and place**: mid-80s neon, late-80s network, early-90s teen and cable, mid-90s console. Default: mid-80s neon.
- **Sub-look**: one from the list. Default: synthwave sunset and grid for music, network ident for logos, cable news for information.
- **Palette**: 4 to 6 hues, written as hex values. Default: `#ff2a9d`, `#00e5ff`, `#7a2cff`, `#ff8a00`, `#12002b`.
- **Type treatment**: chrome, gradient, outline or flat. Default: gradient fill with a 4 px outline and hard shadow.
- **Frame**: the delivery size, plus where the 4:3 box sits. Default: centred, with pattern or grid filling the sides.
- **Tape layer**: none, light or heavy. Default: light.
- **Frame rate**: default 30 fps (the era's video rate); 24 only when the piece cuts into film-rate footage.
- **Music era**: sets tempo for motion. Default: 100 to 120 bpm.

## Build it

### Cycles route

Works today through `blender.preview` and `blender.render`, for chrome type, flying logos, spheres over checker floors and 3D grids.

1. Type: a text object with extrude 0.05 to 0.15 and bevel depth 0.01 to 0.03 of the letter height, converted in the script so the bevel is real geometry.
2. Chrome: metallic 1, roughness 0.02 to 0.08. The reflection is the look, so build the environment on purpose: a two-tone gradient world (sky blue to white above the horizon, dark brown to tan below) with a hard line at the horizon. Paint it as an image with `svg.render` or build it from a gradient and a colour ramp set to constant.
3. Glint: animate one small bright area light across the logo in 12 to 20 frames, or rotate the environment by 20 to 40 degrees over the move.
4. Neon grid: a plane with an emission grid texture (line width 1 to 2 percent of a cell), strength 3 to 8; scroll the texture, not the plane.
5. Glow: the compositor Glare node (`CompositorNodeGlare`) on values above 1.
6. Samples 64 to 128 are enough: there is no soft light to resolve. Render at the delivery size; the tape layer comes after.

### EEVEE route (GPU machines, being built)

Blender 5.3 EEVEE suits this look: flat emission, simple metals and short pieces.

- Chrome needs ray tracing on (`scene.eevee.use_raytracing = True`) so letters reflect each other; without it only the world shows in the metal, which is acceptable for a single flat logo.
- `scene.eevee.taa_render_samples` 32 to 64.
- **Works on both**: emission grids, gradient worlds, the Glare node.
- **Better in Cycles**: the early computer graphics sub-look, where hard mirror reflections between spheres and exact shadows carry the picture.

### In a page or shader

Most of this style is flat and belongs here.

- **Grid and sun in a shader** (`glsl.render`): project a floor by dividing by the vertical distance from the horizon, draw lines where the fractional part of the floor coordinate is under a width, scroll one coordinate with time; the sun is a circle with a vertical gradient and bands removed where a sine of the height is negative, the bands growing toward the bottom.
- **Lower thirds, title cards, patterns** (`web.capture`): HTML and SVG with CSS gradients, `-webkit-text-stroke` or stacked text shadows for outlines, a hard `text-shadow` for the drop. Capture with alpha when the result overlays footage.
- **Chrome type without 3D**: a vertical gradient with a sharp horizon (light blue to white above, dark brown to tan below), a dark outline and a white inner highlight, as on the Glitch, CRT and Y2K screen page.
- **Banded gradients**: quantise the gradient to 8 to 16 steps in the shader or draw it as stripes; add ordered dither for the 16-bit sub-look.
- **Stills** (`svg.render`): Memphis patterns and title cards as SVG, with a seed for the scatter kept in the source.

### On footage

Shrink the footage into the 4:3 box, lower its saturation slightly, soften chroma, and put the graphics over it. Portraits get a hard-edged frame and a drop shadow, never a soft vignette.

### Tape layer

Apply last, lightly, on the finished picture. The steps and their order are on the Glitch, CRT and Y2K screen page (reduce, channel shift, chroma blur, noise, vignette). Run filter chains in a `sandbox.run` bash entry: `noise`, `blend`, `geq` and `curves` are not on the `ffmpeg.run` allowlist. A single-pass `glsl.render` shader does the same.

### Notes that hold on every route

- Decide the year first. Mixing 80s neon with 90s Memphis in one piece reads as a costume.
- Keep text inside the 4:3 title-safe box even when the delivery is vertical.
- Glow and tape are finishing layers. If the piece does not read as the era without them, the design is wrong.
- Motion comes from the music: one move per bar, glints and wipes on beats.
- Compute the grid in world space (lines at a fixed spacing, scrolled by camera travel) so lines thicken toward the viewer and stay locked to the horizon. Where a cell shrinks below about 4 px, fade the lines into their average glow, or they shimmer into moiré.
- Glow is double: a tight one of 3 to 4 px and a wide one of about 30 px, both made from a layer that holds only the neon (grid, rims, sun, tube lettering) and added on top. Glow never lifts the whole frame: the top of the sky stays near navy-black.
- Neon shadows are the colour of the element, heavily blurred, never black.
- The sun's bands widen toward the bottom and drift downward.
- Keep two clocks: the scene clock may be stepped or stuttered, the tape clock (noise, tracking) always runs.

### Grade and finish

- **View transform:** Standard; these are display colours, not scene light.
- **Contrast:** Medium. Blacks lifted to 4 to 6 percent, whites just under clipping.
- **Palette and saturation:** High saturation held inside video-safe limits: no channel above 235 or below 16 in 8-bit before the tape layer.
- **Texture and order:** Glow on lines and type, then chroma blur 2 to 3 px, a channel offset of 1 px, noise 3 to 5 percent, a faint vignette. Scan lines only when the brief shows a television.
- **Measure:** dominant hues number 4 to 6; text readable on every frame; black level 4 to 6 percent.
- **Apply with:** `glsl.render` (one pass), or FFmpeg in `sandbox.run`.

### Sound

- **Palette:** Analogue and FM synthesisers: a bright electric-piano bell, rubbery FM bass, wide pads, arpeggios, brass stabs; drums with gated reverb on the snare and big toms. Idents end on a held chord with a sparkle. News uses brass and timpani fanfares. 90s pieces add breakbeats, record scratches and orchestra hits.
- **Tempo and rhythm:** 100 to 120 bpm for 80s pieces, 110 to 130 for 90s openers. An ident is 3 to 5 seconds with the logo landing on the last strong beat.
- **Mix and effects:** Chorus on pads and bass, plate reverb, a little tape saturation and a high roll-off above 12 kHz. -14 LUFS for social delivery.
- **Made with:** `music.midi` and `music.render` for the bed, `sound.patch` (FM and subtractive patches), `sound.design` (sweeps, sparkles, tape hiss), `mix.build`.

### Operations and skills used today

`glsl.render`, `web.capture`, `svg.render`, `blender.preview`, `blender.render`, `sandbox.run`, `image.pixel_clean`, `measure.layout`, `measure.visual`, `measure.cuts`, `image.sheet`.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "A banded sun over a scrolling neon grid, two seconds, with no glow or tape layer.",
  "style": "Retro 80s and 90s broadcast",
  "checks": [
    "four to six hues, all from the brief's list",
    "grid lines do not shimmer near the horizon",
    "frame 30 equals frame 0 (one cell of travel)"
  ],
  "op": "glsl.render",
  "params": {
    "shader": "src/grid.frag",
    "width": 512,
    "height": 512,
    "seconds": 2,
    "fps": 30
  },
  "sources": [
    "src/look.md",
    "src/grid.frag"
  ]
}
```

- `src/look.md`: the look brief.
- `src/grid.frag`: one fragment shader: a horizon at 45 percent of the height, a sky gradient, a sun with bands that widen toward the bottom, and a floor grid from depth = constant divided by distance under the horizon, scrolled one cell a half second, its lines faded where a cell is under 4 px.

**Pull.** `glsl.render` with the recipe's parameters writes `out/shader.mp4`.
**Judge first.** hue clusters in `sandbox.run`; `measure.visual` of frame 30 against frame 0; a crop at the horizon on an `image.sheet`.

## Motion

- Flying logos travel a smooth arc from far to near and settle with a small overshoot; 2 to 3 seconds of travel, then a hold of at least 1 second.
- Spins are about one axis, a whole number of turns, ending square to the camera.
- Wipes, slides, pushes and tile flips replace cuts. Each lasts 8 to 15 frames.
- The grid scrolls at constant speed, one cell per beat or per half beat.
- Type arrives letter by letter or as a block slide; blinking text is on for 15 frames and off for 15.
- 30 fps on ones for video pieces; the 16-bit sub-look scrolls at 60 fps and animates sprites at 10 to 15.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Author at 4:3 standard definition before any effect. | `glsl.render`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `animation` | Animate with simple keyed moves, spins and wipes (`web.capture` or `blender.render`). | `web.capture`, `blender.render`, `blender.preview` | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `sound` | Tempo and rhythm: 100 to 120 bpm for 80s pieces, 110 to 130 for 90s openers. An ident is 3 to 5 seconds with the logo landing on the last strong beat. | `measure.cuts`, `music.midi`, `music.render`, `sound.patch` | `measure.cuts`: **Beat lock**: `measure.cuts` times of wipes and cuts fall within 2 frames of a beat. |
| `deliver` | Encode to a composite signal so imperfect luma and chroma separation makes rainbows and dot crawl. | `media.verify`, `measure.visual`, `glsl.render`, `sandbox.run` | `media.verify`: `media.verify` reports the declared raster and frame rate |

## Loop

**Look brief.** Retro 80s and 90s broadcast adds these lines to `src/look.md`, each with a value: year and place, sub-look, palette as hex values, type treatment, frame and 4:3 box, tape layer, frame rate, music era. The defaults are under Define the look first; keep a default only when the request does not contradict it.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then `docs/styles/glitch-crt-and-y2k-screen.md` when a tape layer is wanted, and the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes retro 80s and 90s broadcast look right"}`; `docs_list {q: "what goes wrong with retro 80s and 90s broadcast"}`; `docs_list {q: "how do I check retro 80s and 90s broadcast is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.layout` confirms all text sits inside the centred 4:3 title-safe box; count dominant hues with a palette extraction in `sandbox.run`, 4 to 6 clusters covering over 90 percent of pixels and each within the brief's hex list; compare a frame with the reference board using `measure.visual`; read the text on the frame after the tape layer. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one flat still with the palette, layout and type and no glow or tape, check: it reads as the chosen year, and text is inside the 4:3 box by `measure.layout` · 2 type treatment, gradients and glow on that still, check: 4 to 6 dominant hues, all from the brief's list · 3 motion at the era's cadence, locked to the music (lookup), check: moves land on beats and the end frame holds at least 1 second · 4 the tape layer (lookup), check: text still readable on every judged frame and black level 4 to 6 percent · 5 sound bed and mix, check: every earlier check still passes. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: chrome or gradient fills keep their darkest letter part 3:1 against the sky behind.
Measure on the render:
- **Title-safe**: `measure.layout` on frames with text; everything inside the centred 4:3 box at 80 percent.
- **Palette**: 4 to 6 dominant hue clusters cover over 90 percent of pixels before the tape layer.
- **Readability**: text read back from the final frames matches the script.
- **Black level**: darkest region 4 to 6 percent after the tape layer.
- **Beat lock**: `measure.cuts` times of wipes and cuts fall within 2 frames of a beat.

Common failures:
1. Tape and glitch piled on until the design disappears. Fix: judge rung 1 with no finishing layers.
2. Modern type (thin geometric sans, lower case, tight tracking). Fix: bold capitals, wide tracking, outline and hard shadow.
3. Soft, many-stop gradients and soft shadows. Fix: two or three stops, banded; hard offset shadows.
4. Too many colours. Fix: return to the 4 to 6 hex values of the brief.
5. Chrome that reflects nothing. Fix: build the two-tone horizon environment.
6. Mixed eras. Fix: choose one year and remove what does not belong to it.

## Not available yet

- A packaged set of era fonts, patterns and lower-third templates is not in the product; build them in the page source. Check the font library for a bold condensed sans and a script face before designing around one.
- No measured check for "reads as the chosen year" exists; it is judged by eye against the reference board.
- An interlaced, field-based output (60 fields a second) is not produced by any operation; pieces are progressive.

Not verified for this page:

- Nothing was rendered. The settings are starting values from general practice.
- Blender names on this page (`CompositorNodeGlare`, `use_raytracing`, `taa_render_samples`) were found in Blender 5.3.0's source; their behaviour was not run. CSS `-webkit-text-stroke` in the capture browser was not tried.
- The public skills under Practice were read as text; none of their code was run. They cover the neon and synthwave sub-looks well and the news, Memphis and home-video sub-looks hardly at all: those rest on general practice.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From nexu-io/open-design: webgl-neon-grid example (Apache-2.0).**
- **What it teaches**: the whole synthwave scene from one fragment shader with no textures: a horizon split; above it a sky gradient, a round sun cut by horizontal bands and hashed stars; below it a floor grid from depth = constant divided by the distance under the horizon and x = screen x times depth, scrolled with time, its lines thinning and fading toward the horizon. Two palettes: outrun (magenta to indigo sky, orange to pink sun, cyan and magenta grid) and vaporwave (pastel teal and pink, softer sun, wider grid).
- **Agent loop**: define the look (choose the palette first) and write source (one shader file).
- **Does not transfer**: its live preview host; here the shader runs through `glsl.render`.

**From Kivacore/animaguru-claude-plugin: animaguru-synthwave-y2k (MIT).**
- **What it teaches**: the grid in world space with a fade below 4 px cells; the sun as a three-stop gradient (pale yellow, orange, magenta) with slats in its lower half; the double glow from a neon-only layer; chrome lettering as a heavy italic sans with a hard horizon band near the middle, a stepped extrusion, one shine sweep and one star glint; the tape chain in a fixed order (row wobble and tears, chroma bleed with luma kept sharp, noise and dropouts, tracking bars, then scan lines with every other row 10 to 15 percent darker); cadence of at most one or two glitches a second, a few passages stepped to 15 fps, and reading moments kept clean.
- **Agent loop**: define the look (pure 80s, Y2K desktop or both; how worn the tape; which words get chrome and which neon) and judge (grid stability near the horizon, chrome legibility under glow, the slam frames one by one, glitches kept off essential text).
- **Does not transfer**: its PixiJS workspace and asset generation; here the page is captured with `web.capture`.

**From FrancoStino/opencode-skills-collection: synthwave (MIT).**
- **What it teaches**: the look on a page: near-black or deep purple ground (`#0B0C10`, `#110022`), cyan `#00FFFF`, hot pink `#FF00FF` and yellow `#FFFF00` accents, glow built from stacked text shadows that start white and end in the accent, a script face for sign lettering and a heavy italic sans for titles, the floor grid as a 3D-transformed plane.
- **Agent loop**: write source.
- **Does not transfer**: named web fonts must be in the font library or supplied in `assets/`.

**From izynu/ochrelle: ochrelle-vaporwave (MIT).**
- **What it teaches**: vaporwave is not outrun. It pairs one ancient element (a classical bust or column) with one obsolete technology (an early desktop window, a floppy disk, mall signage) on a deep violet ground with pink, cyan and mint spent on focus points; glitch is an accent, never constant; Japanese text is used as real signage, not decoration.
- **Agent loop**: define the look (which of the two, before any drawing) and judge (the lazy-imitation table: every surface neon, constant strobing, a random statue in a corner).
- **Does not transfer**: web product guidance.

**From nexu-io/open-design: hps-retro-tv example (Apache-2.0), and arjun988/blender-skills: neon-retrofuturism (MIT).**
- **What they teach**: an 80s television deck look (warm cream ground, amber and brick-red accents, heavy serif titles with a hard shadow, test-card colour bars, light scan lines); and for 3D, the four fixed ingredients: sunset gradient, perspective grid, chrome and neon.
- **Agent loop**: define the look.
- **Does not transfer**: both are thin on technique.

## Sources

- **Practice restated from** https://github.com/nexu-io/open-design (Apache-2.0)
- **Practice restated from** https://github.com/Kivacore/animaguru-claude-plugin (MIT)
- **Practice restated from** https://github.com/FrancoStino/opencode-skills-collection (MIT)
- **Practice restated from** https://github.com/izynu/ochrelle (MIT)
- **Practice restated from** https://github.com/arjun988/blender-skills (MIT)
- Blender source, version 5.3.0, for the property and node names: https://projects.blender.org/blender/blender

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `glsl.render` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/grid.frag`) once · search: "Retro 80s and 90s broadcast", "synthwave", "world.render.json"
2. **Fix the look** (write year and place, sub-look, palette, type treatment, frame, tape layer, frame rate to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `glsl.render` · world `world_change` · check: **Title-safe**: `measure.layout` on frames with text; everything inside the centred 4:3 box at 80 percent · search: "outrun", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `glsl.render` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Synthwave sunset and grid", "Network ident with chrome type"
4. **Lay out the assembly** (split `src/grid.frag` into three fenced blocks, one per part, a blank line above and below each fence, each a pass-through) · ops `glsl.render` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "merged by lines"
5. **Build sky** on its own branch (its block of `src/grid.frag`: the sky and sun function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: **Palette**: 4 to 6 dominant hue clusters cover over 90 percent of pixels before the tape layer · search: "retro 80s sky"
6. **Build grid** on its own branch (its block of `src/grid.frag`: the grid function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: **Palette**: 4 to 6 dominant hue clusters cover over 90 percent of pixels before the tape layer · search: "retro 80s grid"
7. **Build tape** on its own branch (its block of `src/grid.frag`: the tape layer function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: **Palette**: 4 to 6 dominant hue clusters cover over 90 percent of pixels before the tape layer · search: "retro 80s tape"
8. **Assemble** (Assemble by merge below) · ops `glsl.render` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.cuts`, `measure.layout` · world `world_change` · check: every item under Checks, legible text included · search: "Retro 80s and 90s broadcast grade", "Retro 80s and 90s broadcast sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`sky` builds its block of `src/grid.frag`; `grid` builds its block of `src/grid.frag`; `tape` builds its block of `src/grid.frag` · merge order: sky, then grid, then tape; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: each function sits between comment fences with a blank line around it; `main` is trunk's; a clash inside one is `take_ours` or `take_theirs` by the render. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Synthwave sunset and grid sub-look's values into `src/look.md`, take-b the Network ident with chrome type values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
## The signal itself (ntsc-rs)

For real colour bleed, dot crawl, head-switching noise and tracking faults, run `ntsc-rs-cli` in a `sandbox.run` bash script over the finished clip (amd64 engines): `-c ffv1 -j '{"version":1,"random_seed":7,...}'`, then FFmpeg to H.264. Raise `chroma_delay_horizontal` and `chroma_lowpass_in` for more bleed, `head_switching` and `tracking_noise` for tape; keep `random_seed` fixed so a re-render matches. Measured 14 Dec on SMPTE bars (640x480, 1 s, Debian GStreamer 1.24): the mean chroma error against the source grew from 22.3 to 23.8, 25.3 and 28.2 as chroma_delay_horizontal went 0, 3, 6, 12, the same seed gave identical frames, and a second of 640x480 took 0.4 s and 169 MB. Source: https://github.com/valadaptive/ntsc-rs (the program GPL-3.0, its signal library MIT OR ISC OR Apache-2.0).
