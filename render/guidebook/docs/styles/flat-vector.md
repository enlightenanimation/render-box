---
name: flat-vector
title: Flat vector
description: Pictures built from solid-colour shapes with clean edges and no photographic light: the default look of explainers, infographics and app promos.
aliases: flat design, flat illustration, vector illustration, vector animation, corporate illustration, infographic style, flat 2d, svg animation, icon animation, explainer style, geometric flat, 扁平风格, 矢量插画, 扁平化
not: Choreographed type, grids and transitions belong to Motion graphics; words as the whole picture belong to Kinetic typography.
---

# Flat vector

Pictures built from solid-colour shapes with clean edges and no photographic light. It is the default look of paid explainers, infographics and app promos.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Corporate flat.** Figures with small heads and long bent limbs, 4 to 6 saturated colours on white, no outlines, no faces beyond a nose line. Also called corporate memphis, alegria style, tech illustration people. Differs by: Palette: 4 to 6 saturated colours plus white ground; skin in non-natural hues is common; Head height about 1/9 of the figure; limbs 1.5 times natural length, bent in arcs; No outlines; faces reduced to a nose line or nothing; Moves: limbs swing on arcs of 0.6 to 0.8 s with 2 to 3 frames of overlap at wrists and feet; One prop or plant per scene as scale. Route: `web.snapshot` > `web.capture`. Tell it apart by: Colour count of a still is 8 or fewer after quantising; No stroke attributes on figure shapes; Against Flat character animation: no shadow tone and no facial features.
- **Flat character animation.** Characters from circles and rounded rectangles, one shadow tone at 15% darker, limbs as thick strokes with round caps. Also called flat design characters, vector cartoon. Differs by: Bodies from circles and rounded rectangles (corner radius 20 to 40% of width); One shadow tone 15% darker, placed on one side only; Limbs as strokes of 12 to 20 px with round caps, bent with two-bone chains; Blink every 3 to 5 s for 3 frames; walk cycle 24 frames at 30 fps; Rig in `puppet.render` when there are more than two poses. Route: `svg.render` > `puppet.render` or `web.capture`; Blender, if 3D turns are needed: Cycles route (today) with emission materials, orthographic camera, Standard view transform; EEVEE route (GPU machines, being built) the same scene with engine `BLENDER_EEVEE` and `scene.eevee.taa_render_samples` 8 to 16. Tell it apart by: Each character uses 5 or fewer fills; A walk cycle's first and last frame match (`measure.visual` under 0.01); Against Corporate flat: natural proportions and a face.
- **Geometric abstract flat.** Only circles, squares, triangles and lines in 3 or 4 colours, rotating and tiling on a grid. Also called bauhaus style, geometric shapes animation. Differs by: Shapes: circle, square, triangle, line only; 3 or 4 colours plus ground; Grid of 4 to 8 cells; every move is a rotation of 90 degrees, a slide of one cell or a scale to zero; Moves 0.4 to 0.6 s, staggered 60 ms by cell index; Loops of 4 to 8 s. Route: `web.snapshot` > `web.capture`; Blender, if 3D turns are needed: Cycles route (today) with emission materials, orthographic camera, Standard view transform; EEVEE route (GPU machines, being built) the same scene with engine `BLENDER_EEVEE` and `scene.eevee.taa_render_samples` 8 to 16. Tell it apart by: Loop seam under 0.01 (`measure.visual`); Colour count 5 or fewer; Against Motion graphics narrow sense: stays on a visible grid with primitive shapes.
- **Gradient flat.** Each shape carries a two-stop gradient of the same hue (10 to 20% lightness change) and grain at 3 to 5%. Also called flat 2. Differs by: Each shape: two-stop gradient of one hue, lightness change 10 to 20%; Grain overlay 3 to 5% monochrome, fixed (not animated) or changing every 4 frames; Soft inner shadows built from a blurred, clipped copy (blur 20 to 40 px); Palette of 3 hues with a dark ground works best; No outlines. Route: `web.snapshot` > `web.capture`. Tell it apart by: A still has visible grain (local variance above zero in flat areas); Hue count stays 3 to 5 after ignoring lightness; Against Noise gradients (Shader): shapes keep hard silhouettes.
- **Icon and UI motion.** 24 px grid, 2 px strokes, moves of 150 to 400 ms, loops under 2 s, delivered as Lottie or frame strips. Also called animated icons, micro-interactions, lottie icons. Differs by: Artboard 24 or 48 px grid, drawn at 8 times for video; Stroke 2 px at 24 px size, round joins; Duration 150 to 400 ms per move; loop under 2 s; Ease: fast out, slow in (cubic-bezier 0.2, 0, 0, 1); Deliver Lottie JSON plus a PNG strip. Route: `lottie.render` or `web.capture` > `media.transcode`. Tell it apart by: `media.probe`: loop length under 2 s and first frame equals last; Stroke width is one value across the set; Against Shape burst: it is one object changing state, not an accent.
- **Infographic flat.** Charts, icons and numbers on a strict grid, one accent colour for the data, counters and bars that grow. Also called animated infographic, data flat. Differs by: Grid of 12 columns; charts take 6 to 8; One accent colour for the data, greys for everything else; Bars and lines grow over 0.6 to 1 s; numbers count up with tabular figures; Labels at least 4% of frame height; Data comes from a file; never typed into the page. Route: `sandbox.run` (data) > `web.capture`. Tell it apart by: Bar heights match the data within 3% (`measure.layout` on a snapshot); tesseract in `sandbox.run` reads every final number; Against Flat character animation: no figures; the data is the subject.

## What makes it read

1. Three to five colours plus one or two neutrals for the whole film. Every fill is one of them.
2. Fills are solid. If gradients are used, each has two stops within 10% lightness of each other.
3. One stroke rule: either no outlines, or a single width (2 to 4 px at 1080p) with round caps and joins everywhere.
4. Corner radius is one value per size class (for example 8, 16 and 24 px).
5. Depth comes from overlap, scale and a single shadow style, never from perspective or blur.
6. Characters are simple: head, torso and limbs as plain shapes, faces of two dots and a line.
7. Edges are anti-aliased and sharp; no texture, grain or glow unless the brief asks for a paper variant.
8. Shapes morph or slide between ideas instead of hard cutting.

## Define the look first

- Palette: default one ground (#F4F1EA or #0F172A), one ink, two accents, one neutral. Write the hex values in a `look.json` in the world. The accents fill 10 % of every frame or more: ink on the ground alone reads as line art, not flat vector.
- Line: default none. If outlined, 3 px ink.
- Light: default none. One long shadow at 45 degrees, 12% black, or none.
- Camera: flat and orthographic. Moves are pans and scale changes of the whole scene group.
- Motion: one easing family (cubic out for entrances, cubic in-out for travel), 300 to 600 ms.
- Texture: none (`measure.grade` `texture.grain` under 1).
- Type: one geometric sans from the library in two weights.

## Build it

### Cycles route

Use only when the scene needs real 3D turns. Orthographic camera, every material an Emission shader with strength 1, world black with strength 0, view transform Standard, look None, filter size 0.5 px, film transparent if layering. No lights. Shadows are separate flat meshes. That is the Cycles route and works today on any machine.

EEVEE route (GPU machines, being built): the same scene with engine `BLENDER_EEVEE`. Emission-only materials need no lights or ray tracing, so set `scene.eevee.taa_render_samples` to 8 to 16 for clean edges and leave shadows off. There is no Bloom setting in this EEVEE; glow, if wanted, is added in the compositor or the page. It suits flat work because frames cost a fraction of a Cycles frame.

### In a page

1. Draw each scene as inline SVG inside a HyperFrames page (`index.html` with `data-composition-id`, `data-width`, `data-height`, `data-duration`). Give every moving part its own `<g>` with an id and set `transform-box: fill-box; transform-origin: center`.
2. Register one seekable timeline under `window.__timelines["main"]`. On the hosted engine use the carried GSAP paused timeline; on the open engine use the Web Animations API with `currentTime = t * 1000`, or Anime.js 4.5 copied from `/opt/tools/vendor/anime` by an earlier `sandbox.run`.
3. Entrances: scale 0.8 to 1 with opacity 0 to 1 over 400 ms, cubic out, 40 to 80 ms stagger between siblings. Stroke draw-on: set `stroke-dasharray` to the path length and animate `stroke-dashoffset` to 0, duration in proportion to length (about 800 px a second).
4. Morphs: interpolate two paths that have the same number of points. Until flubber is in the image, write both shapes with equal point counts by hand.
5. Check with `web.snapshot` at three times (one call with items), then `web.capture` once, with `params.seconds` left out.

### As stills or frame sequences

Write one SVG per frame from a Python script in `sandbox.run`, rasterise with `resvg` (on PATH) and encode with ffmpeg. Use this for charts and diagrams that are generated from data. `svg.render` does one still; send many as one call with items.

### As Lottie

A Lottie JSON with shape layers renders to MP4 at its own size and rate. Use it when the deliverable must also ship as a Lottie file.

### Grade and finish

- **View transform:** None. Author in sRGB hex; tag the output as BT.709.
- **Contrast:** By design: text and key shapes at a contrast ratio of at least 4.5:1 against their ground. No shading curves.
- **Palette and saturation:** Three to five brand colours plus neutrals, used by role (60-30-10). No colour outside the token list.
- **Texture and order:** None by default. Optional subtle grain (2 to 3 %) or a risograph misregistration for editorial looks. Check that encoding does not band flat fields: add 1 % dither noise before encoding if it does.
- **Measure:** Unique colours close to the token count (allowing anti-aliasing); contrast ratios; no banding after encode.
- **Apply with:** `web.capture`, `svg.render`, `lottie.render`, `media.transcode` (CRF low enough for flat colour).

### Sound

- **Palette:** Clean and friendly: plucked synths, marimba, muted guitar, hand claps, a round bass, light drums. Interface-like effects: soft pops, clicks, swishes, a rising chime for success. Nothing gritty.
- **Tempo and rhythm:** 100 to 120 bpm, four-bar phrases; scene changes on bar lines.
- **Mix and effects:** Bright and tidy. One short sound per shape event, tuned to the music's key, 6 to 10 dB under the music. No reverb tails longer than 0.5 s. -14 LUFS.
- **Made with:** `score.from_cuts`, `music.midi` + `music.render` (Surge XT plucks, VCSL marimba), `sound.design` (pops, swishes), `mix.build` profile social.

### Operations and skills used today

`web.capture`, `web.snapshot`, `svg.render`, `svg.trace`, `lottie.render`, `manim.render`, `sandbox.run` (resvg, Pillow), `measure.layout`; library icons, emoji and fonts; skills `render-box-pages`, `render-box-timefunc`, `render-box-web-motion-libraries`, `render-box-lottie-thorvg`.

### Worked source

A first-test source for this style is in `examples/common/grid/flat-vector/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One flat square slides and settles on a plain ground, two seconds.",
  "style": "Flat vector",
  "checks": [
    "60 frames at 512 by 512",
    "two captures of the page are identical frame for frame",
    "the square ends within 2 px of its target"
  ],
  "op": "web.capture",
  "params": {
    "fps": 30
  },
  "sources": [
    "index.html",
    "src/look.md"
  ]
}
```

- `index.html`: an inline SVG at 512 by 512 with three flat fills and no gradient; one square moves 160 px with an ease-out, driven only by the capture's seek time.
- `src/look.md`: the look brief.

**Pull.** `web.capture` with the recipe's parameters writes `out/capture.mp4`, its length set by the page's own `data-duration` (2 seconds here).
**Judge first.** `media.verify` for size and count; `measure.layout` on a `web.snapshot` at 1.9 s for the end position; `measure.visual` between two captures.
**Worked source.** `examples/common/grid/flat-vector/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

24 or 30 fps, on ones. Ease everything; nothing moves linearly except constant rotations. Overshoot 3 to 8% on scale entrances, settled within 4 frames. Hold each composed frame at least 1.5 seconds. Idle loops: rotation at a constant rate, or a sine wiggle of 2 to 4 degrees with a 2 to 4 second period, with every period dividing the loop length.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Work on a fixed grid such as 24 by 24, and draw a separate 16 pixel version on its own grid. | `web.capture`, `measure.layout`, `measure.grade`, `blender.render` | `measure.layout`: `measure.layout` finds every shape inside the declared padding box |
| `animation` | Camera: flat and orthographic. Moves are pans and scale changes of the whole scene group. | `measure.grade`, `sandbox.run` | `measure.grade`: `measure.grade` on a snapshot: `palette.colours` (5 bits a channel, each holding 0.1 % of the pixels or more) ... |
| `sound` | Tempo and rhythm: 100 to 120 bpm, four-bar phrases; scene changes on bar lines. | `score.from_cuts`, `music.midi`, `music.render`, `sound.design` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `deliver` | Optimise with SVGO from a config file, then check with `web.snapshot` and `measure.layout`. | `web.snapshot`, `measure.layout`, `measure.visual`, `web.capture` | `measure.visual`: `measure.visual` between two captures of the same page shows no difference |

## Loop

**Look brief.** Flat vector adds these lines to `src/look.md`, each with a value: palette, line, light, camera, motion, texture, type. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes flat vector look right"}`; `docs_list {q: "what goes wrong with flat vector"}`; `docs_list {q: "how do I check flat vector is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` on a snapshot: `palette.colours` (5 bits a channel, each holding 0.1 % of the pixels or more) is the palette size plus anti-aliasing blends, under 40, the two accents hold 10 % of the frame or more in `palette.top`, and `texture.grain` is under 1; `measure.layout` on the SVG frame: no text outside the safe area, nothing overlapping; Two snapshots at different times differ, and two at the same time are identical. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: count distinct colours in a snapshot after quantising to 5 bits a channel: it should be the palette size plus anti-aliasing blends (under about 40 clusters) · 2 the full palette, line and light on that still, check: `measure.layout` on the SVG frame: no text outside the safe area, nothing overlapping · 3 motion at the look's own cadence (lookup), check: two snapshots at different times differ, and two at the same time are identical · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "flat-vector"` on each still; it checks no outlines (`lines.density` at most 1.1); no black ink outlines (`lines.luma` at least 15); no texture (`texture.grain` at most 0.15); flat fills, no gradients (`tone.levels` at most 14); accents fill a tenth of every frame (`hues.chroma_share` at least 10). A take that fails it does not read as this style, however its colours look.
- `measure.grade` on a snapshot: `palette.colours` (5 bits a channel, each holding 0.1 % of the pixels or more) is the palette size plus anti-aliasing blends, under 40, the two accents hold 10 % of the frame or more in `palette.top`, and `texture.grain` is under 1. More means stray colours.
- `measure.layout` on the SVG frame: no text outside the safe area, nothing overlapping.
- Two snapshots at different times differ, and two at the same time are identical.

Common failures:
- Muddy palette: too many near colours. Fix by snapping every fill to `look.json`.
- Slide feel: nothing moves between cuts. Fix with one idle loop and one transition morph per scene.
- Mixed stroke widths after scaling groups: set `vector-effect: non-scaling-stroke` on stroked paths.

## Not available yet

- flubber: morphs between any two shapes without matching point counts.
- picosvg and skia-pathops: flatten a supplied SVG to plain fills and do boolean operations.
- Revideo: scenes as TypeScript with a headless render function.
- GL Transitions: shader wipes between scenes.
- Rigby2D: a rigged character from a layered file.
- svgpathtools: path lengths and points along a path for draw-on timing.
- For the Corporate flat sub-look: Rigby2D.
- For the Flat character animation sub-look: Rigby2D, flubber.
- For the Geometric abstract flat sub-look: mo.js.
- For the Icon and UI motion sub-look: Lottie Export for Grease Pencil (Blender extension).
- For the Infographic flat sub-look: Vizzu, RacingBars.
- For the grade: coloraide (palette and contrast maths); lutgen-rs.

Not verified for this page:

- Nothing was rendered for this page. The Blender settings are standard practice, not tested on the image's Blender. GSAP is on the hosted image only; Anime.js was load-tested in a page but, per the live skill, not through `web.capture`.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: Tutorial (60-30-10). Nothing was rendered.
- Sound: shares the Motion graphics tutorial; no tutorial of its own. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From iart-ai/web-animation-skills/skills/svg-animation (MIT).**
- **What it teaches**:
  - Draw-on without measuring: put `pathLength="1"` on the path, set `stroke-dasharray:1; stroke-dashoffset:1`, animate the offset to 0. Erase by animating back. Drawing follows point order: reverse the path data to draw the other way.
  - Morphs: both shapes need identical command structure to animate `d` directly; otherwise use a morph library.
  - Motion along a path: CSS `offset-path: path(...)` with `offset-distance` 0 to 100%, or a motion-path plugin with auto-rotate.
  - Filters as motion: animate `feDisplacementMap` scale (wobble), `feGaussianBlur` stdDeviation (focus pull). They are paint-heavy: keep the filtered region small.
  - Optimiser settings: keep `viewBox`; turn off id clean-up and viewBox removal, because CSS and script address ids.
  - Inline the SVG in the page (an `<img>` SVG cannot be reached by page code); explicit `viewBox`, no fixed width and height.
  - One driver per file: CSS keyframes, or a script timeline, or SMIL. Never two.
  - Checks: stills at start, middle and end; no stroke outside the viewBox; no accidental linear easing on a draw-on.
- **Agent loop**: write source, then judge (three stills).
- **Does not transfer**: `prefers-reduced-motion` handling matters for live pages (`interactive.play`), not for captured films. `svg.render` makes stills only: animated SVG goes through `web.capture`.

## Sources

- https://www.youtube.com/watch?v=Cz-GcIITNrs (motion design principles, transcript read)
- https://www.reddit.com/comments/1xom5wc and https://www.reddit.com/comments/1wgxv94
- https://github.com/veltman/flubber , https://github.com/googlefonts/picosvg , https://github.com/midrender/revideo
- Corporate flat: https://www.youtube.com/watch?v=lFb7BOI_QFc
- Corporate flat: https://www.youtube.com/watch?v=Xhc0VPu3cH8
- Flat character animation: https://www.youtube.com/watch?v=Grx0hb-g1pw
- Flat character animation: https://www.youtube.com/watch?v=t1LpFn1OHa0
- Geometric abstract flat: https://www.youtube.com/watch?v=o_l3NiAtoKo
- Geometric abstract flat: https://www.youtube.com/watch?v=Q_ROGVLc4TA
- Gradient flat: https://www.youtube.com/watch?v=qrGHs4d0yt0
- Gradient flat: https://www.youtube.com/watch?v=TGxwpqRDn8E
- Icon and UI motion: https://github.com/gl-transitions/gl-transitions
- Icon and UI motion: https://github.com/airbnb/lottie-web
- Infographic flat: https://github.com/vizzuhq/vizzu-lib
- Infographic flat: https://github.com/hatemhosny/racing-bars
- Grade: https://www.youtube.com/watch?v=RdAEf6A7WwQ
- Sound: https://www.youtube.com/watch?v=VsO9PjTa0b0
- **Practice restated from** https://github.com/iart-ai/web-animation-skills (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Flat vector", "flat design", "world.render.json"
2. **Fix the look** (write palette, line, light, camera, motion, texture, type to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: Signature: run `measure.grade` with `style: "flat-vector"` on each still; it checks no outlines (`lines.density` at most 1.1); no texture (`texture.grain` at most 0.15); flat fills, no gradients (`tone.levels` at most 14) · search: "flat illustration", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Corporate flat", "Geometric abstract flat"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/scene.js`, `src/parts/character.js`, `src/parts/icons.js`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build scene** on its own branch (`src/parts/scene.js`: background shapes; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `lottie.render` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "flat-vector"` on each still; it checks no outlines (`lines.density` at most 1.1); no black ink outlines (`lines.luma` at least 15); no texture (`texture.grain` at most 0.15); flat fills, no gradients (`tone.levels` at most 14) · search: "flat vector scene"
6. **Build character** on its own branch (`src/parts/character.js`: the flat character; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `lottie.render` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "flat-vector"` on each still; it checks no outlines (`lines.density` at most 1.1); no black ink outlines (`lines.luma` at least 15); no texture (`texture.grain` at most 0.15); flat fills, no gradients (`tone.levels` at most 14) · search: "flat vector character"
7. **Build icons** on its own branch (`src/parts/icons.js`: icons and labels; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `lottie.render` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "flat-vector"` on each still; it checks no outlines (`lines.density` at most 1.1); no black ink outlines (`lines.luma` at least 15); no texture (`texture.grain` at most 0.15); flat fills, no gradients (`tone.levels` at most 14) · search: "flat vector icons"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.layout` · world `world_change` · check: every item under Checks, legible text included · search: "Flat vector grade", "Flat vector sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`scene` builds `src/parts/scene.js`; `character` builds `src/parts/character.js`; `icons` builds `src/parts/icons.js` · merge order: scene, then character, then icons; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: palette and corner radius are trunk's `src/look.md`; a both-side clash in `index.html` is `take_both` in layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Corporate flat sub-look's values into `src/look.md`, take-b the Geometric abstract flat values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
