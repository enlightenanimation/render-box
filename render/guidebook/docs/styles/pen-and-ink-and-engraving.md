---
name: pen-and-ink-and-engraving
title: Pen-and-ink and engraving
description: Pictures made only of black marks on paper, where tone comes from the density, width and direction of lines or dots and nothing is filled with grey.
aliases: pen and ink, ink drawing, cross hatching, crosshatch, stippling, engraving, etching, woodcut, linocut, banknote style, blueprint line, technical line drawing, 钢笔画, 版画风格, 铜版画
not: Loose pencil and marker lines belong to Hand-drawn sketch and doodle; machine-drawn curve families belong to Plotter and geometric line art.
---

# Pen-and-ink and engraving

Pictures made only of black marks on paper, where tone comes from the density, width and direction of lines or dots. Nothing is filled with grey.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Banknote engraving.** Parallel curved lines whose thickness swells with tone (0.5 to 4 px at 6 px pitch), one or two line families, single ink colour. Also called engraved money effect, guilloche, line engraving. Differs by: Parallel curved lines at 6 px pitch; width 0.5 to 4 px by tone; A second line family crossing at 30 to 60 degrees in shadows; One ink colour (green, blue or black) on cream. Route: Cycles (works today): `glsl.render` over a tone image; EEVEE (GPU machines, being built): not needed. Tell it apart by: Line pitch constant; width varies; Lines bend with form or a wave field; Exactly one ink colour.
- **Blueprint and technical line.** White or cyan lines 1 to 2 px on blue, or black on white; visible edges solid and hidden edges dashed; no shading. Also called blueprint effect, technical drawing, hidden line. Differs by: Lines 1 to 2 px, white or cyan on blue (hex 1B4F9C) or black on white; Visible edges solid, hidden edges dashed; No fills or shading; dimension text optional. Route: Cycles (works today): `blender.render` with Freestyle (visible and hidden line sets) or the Line Art modifier; EEVEE (GPU machines, being built): same line tools. Tell it apart by: Hidden edges are dashed; Background is one flat colour; No tone gradients.
- **Clear-line comic.** Even 2 px contour and crease lines, flat pastel fills, sparse short hatch marks only in shadow cores. Also called moebius style, ligne claire, clean line and flat colour. Differs by: Contour and crease lines an even 2 px; Flat pastel fills, one per material; Short hatch marks only in shadow cores (tone below 0.25). Route: Cycles (works today): `blender.render` (flat colour pass, Freestyle) then `glsl.render` for sparse hatch; EEVEE (GPU machines, being built): flat fills render fast; same lines. Tell it apart by: Line weight constant within 1 px; Fills are flat; Hatch covers under 15 % of the frame.
- **Cross-hatching.** Two to three hatch directions (0, 60, 120 degrees) added as tone darkens, spacing 5 to 9 px, black on paper white, contour line 2 px. Also called crosshatch shader, hatching, pen shading. Differs by: Hatch layers at 0, 60 and 120 degrees added at tone thresholds 0.7, 0.45, 0.2; Spacing 5 to 9 px; line width 1 to 1.5 px; Seed held for two or three frames; Contour 2 px from Freestyle. Route: Cycles (works today): `blender.render` (tone pass, Freestyle) then `glsl.render`; EEVEE (GPU machines, being built): tone pass only; in-material hatching with Shader to RGB needs EEVEE. Tell it apart by: Darker areas have more line directions; Spacing constant in screen space; Only two colours.
- **Stippling.** Tone carried by dot density: dots 1.5 to 3 px, blue-noise placed, no lines except the contour. Also called stipple, dotwork, pointillism ink. Differs by: Dots 1.5 to 3 px placed by blue noise thresholded against tone; No hatch lines; contour optional at 1 px; Dot pattern fixed for stills; re-seeded every three frames for motion. Route: Cycles (works today): `glsl.render` over a tone image, or `sandbox.run` with a dart-throwing script; EEVEE (GPU machines, being built): not needed. Tell it apart by: Dot size constant; only density varies; No visible grid or clumping; Two colours.
- **Woodcut and linocut.** Thick carved strokes following form, two values only, slight ink mottling and misregistration, strokes 6 to 14 px tapering at ends. Also called linocut, woodblock print, relief print. Differs by: Strokes 6 to 14 px following the surface direction (from the normal pass), tapering at ends; Two values; large solid blacks; Ink mottling 5 to 10 % and a 1 to 2 px misregistration if a second colour is used. Route: Cycles (works today): `blender.render` (tone and normal passes) then `glsl.render`; EEVEE (GPU machines, being built): passes only. Tell it apart by: Strokes follow form, not screen axes; Solid black covers at least 25 % of the subject; Edges are slightly rough.

## What makes it read

1. Two values only: ink and paper. A histogram of the frame has two peaks and under 10 percent of pixels between them (anti-aliasing only).
2. Tone is carried by mark density: about 4 to 6 distinct tone steps, each a clear change in hatch layers or dot spacing.
3. Marks have a consistent scale: line spacing 4 to 10 px at 1080p, line width 1 to 3 px.
4. Lines follow form. On engraving, lines bend around the surface; on hatching, angle changes by plane.
5. A contour line holds the silhouette; it is heavier than the hatching.
6. Highlights are bare paper. At least 20 percent of the subject is left empty.
7. Marks stay attached to objects in motion, or change on purpose every few frames; they never slide.

## Define the look first

- Sub-look. Default: cross-hatching with contour.
- Tone steps and what each step is. Default: 5 steps: paper, one hatch layer at 45 degrees, a second at 135, a third at 0, solid black.
- Line spacing and width in pixels. Default: spacing 7 px, width 1.5 px at 1080p.
- Ink and paper colours. Default: ink #1a1a1a, paper #f3ecdc.
- Wobble: how hand-made the lines look. Default: slight, 0.5 px displacement.
- Motion: locked marks, or re-drawn every 3 to 4 frames. Default: re-drawn on threes.

## Build it

### Cycles route

Cycles only. The approach is to render clean tone and line data, then turn tone into marks.
1. Light simply: one sun plus a dim world, so tone is readable. Materials plain grey (value 0.8, roughness 1) unless local colour matters.
2. Render with `passes: true` to get depth and object ids beside the colour frame; add a normal pass in the script when lines should follow form.
3. Contours: Freestyle (`scene.render.use_freestyle = True`, thickness 2 to 3 px, silhouette, border, crease) rendered with the frame, or a Line Art modifier on a Grease Pencil object. Alternatively detect edges later from depth and object ids.
4. In-material hatching (marks stick to objects): compute tone as the dot product of the normal and a light vector, as in the Toon and cel style's Route A. Make stripes with a Wave Texture (Bands) on UV or Object coordinates at scale 40 to 120. For each tone step, use a Math (Less Than) node to switch on another stripe layer rotated with a Mapping node. Multiply the layers and plug into an Emission shader over the paper colour. For engraving, drive stripe width by tone: compare the wave value with the tone directly, so lines thicken in shadow.
5. Standard view transform; 16 to 32 samples.

### EEVEE route (GPU machines, being built)

Freestyle and Line Art draw the same lines with either engine; EEVEE only makes the tone pass under them faster. In-material hatching tutorials that use Shader to RGB need EEVEE; the pass-then-hatch route on Cycles does not. Set `scene.render.engine = "BLENDER_EEVEE"` (the only EEVEE name in 5.3; `BLENDER_EEVEE_NEXT` is gone). Quality is `scene.eevee.taa_render_samples` (16 to 64). There is no Bloom setting (`use_bloom` does not exist): use the compositor Glare node with Type set to Bloom. Ambient occlusion and screen-space reflection switches are gone too; `scene.eevee.use_raytracing` with `ray_tracing_method` `SCREEN` or `PROBE` replaces them. Shadows are per light (`light.use_shadow`, `use_shadow_jitter`, `shadow_jitter_overblur`) and per object (`visible_shadow`), with `scene.eevee.use_shadows`, `shadow_ray_count` and `shadow_step_count` for the scene. Materials choose `surface_render_method` `DITHERED` or `BLENDED`, and `use_backface_culling`. The Cycles route above stays the one that works today and on CPU machines. Names confirmed in `rna_scene.cc`, `rna_material.cc` and `rna_light.cc` of the 5.3 release source; not rendered.

### In a page or shader

Turn the tone render into marks in screen space with `glsl.render` or a script in `sandbox.run` (NumPy and Pillow):
- Hatching: for each tone threshold (for example 0.8, 0.6, 0.4, 0.2), draw stripes `fract((x*cos(a) + y*sin(a)) / spacing) < width` at that layer's angle wherever tone is below the threshold; combine by minimum.
- Engraving: one stripe set whose phase is bent by depth or by the normal's screen direction, with line width proportional to darkness (`width = (1 - tone) * spacing * 0.9`).
- Stipple: threshold the tone against a blue-noise texture for an even dot field, or place dots by weighted relaxation (more dots where darker), 2,000 to 20,000 dots, radius 1 to 2.5 px.
- Woodcut: threshold tone to two values at 0.5, then cut white stripes into the black where tone is 0.3 to 0.5.
- Wobble: displace sample coordinates by low-frequency noise of 0.5 to 1.5 px; re-seed it every 3 or 4 frames for a hand-redrawn feel.
- Composite the contour lines on top and multiply over a paper texture.
For vector output, trace the two-value result with `svg.trace`, or generate strokes directly as SVG paths and render with `svg.render`; this also feeds plotter-style delivery.

### On footage

Convert to greyscale, raise contrast, optionally cut out the subject with `video.segment`, then apply the same screen-space hatching or stipple. Edges from an edge filter in `ffmpeg.run` stand in for contours. Process at 12 fps or hold marks for 2 to 3 frames to avoid shimmer.

### Notes that hold on every route

- Freestyle names as in the Toon and cel style.
- `glsl.render` re-read: GLSL ES 3.0, Shadertoy-style `mainImage` with `iTime`, `iResolution`, `iFrame`; CPU; parameters shader, width, height, fps, seconds, still.
- FFmpeg has `edgedetect` for the footage route.

### Grade and finish

- **View transform:** None or Standard; the final picture is one ink on paper.
- **Contrast:** Two-tone by construction: tone becomes line density. Render a clean grey tone pass first (soft key, no texture) with a full range, because hatching is derived from it.
- **Palette and saturation:** One ink (near black, or sepia #3B2A1A) and paper (#F3EBDD). Optional single spot colour as a flat underlay.
- **Texture and order:** Slight ink spread (blur 0.5 px then threshold) and paper tooth at 4 %. For old engravings add a faint plate-edge darkening. No grain, no glow.
- **Measure:** Tone preserved: mean ink coverage per region tracks the source luma (correlation at least 0.9); only two colours plus anti-aliasing; line width at least 1.5 px at delivery size so encoding does not erase it.
- **Apply with:** `blender.render` (tone pass, Freestyle), `sandbox.run` (hatching from tone), `svg.render`, high-bitrate encode with `media.transcode`.

### Sound

- **Palette:** Old paper and old rooms: nib scratch, a page turn, a clock, a fire, wind at a window. Music is chamber-sized and early: harpsichord, solo violin or cello, lute, a small organ, a hurdy-gurdy drone. For darker tales, a bowed bass note and a bell.
- **Tempo and rhythm:** 60 to 90 bpm, strict and formal, or a slow dance metre in three.
- **Mix and effects:** A small wooden room (decay about 1 s). Narrow the stereo width and roll off above 8 kHz for an antique air; a faint crackle is optional. -18 to -16 LUFS, quiet overall.
- **Made with:** `music.midi` + `music.render` (VCSL keyboards and strings), `sound.design` (nib scratch), `sound.cues` ambience, `mix.build`. Library: VCSL, ambience.

### Operations and skills used today

`blender.render` with `passes`, `glsl.render`, `sandbox.run`, `svg.trace`, `svg.render`, `ffmpeg.run`, `video.segment`; skills `render-box-glsl`, `render-box-image-convert-vector`.

### Worked source

A first-test source for this style is in `examples/common/grid/pen-and-ink-and-engraving/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "A lit sphere drawn only in black hatch lines on paper, one still.",
  "style": "Pen-and-ink and engraving",
  "checks": [
    "only two colours besides anti-aliasing",
    "line spacing gets tighter in shadow",
    "the lit side is bare paper"
  ],
  "op": "glsl.render",
  "params": {
    "shader": "src/hatch.frag",
    "width": 512,
    "height": 512,
    "still": true
  },
  "sources": [
    "src/look.md",
    "src/hatch.frag"
  ]
}
```

- `src/look.md`: the look brief.
- `src/hatch.frag`: one fragment shader: a sphere shaded by one light, its tone turned into two layers of parallel lines whose spacing follows the tone, pure black on a paper colour.

**Pull.** `glsl.render` with the recipe's parameters writes `out/frame.png`.
**Judge first.** count colours in `sandbox.run`; look at a crop of the shadow edge.
**Worked source.** `examples/common/grid/pen-and-ink-and-engraving/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

24 fps delivery, marks re-drawn on threes or fours (6 to 8 new drawings a second) for a hand-drawn feel, or fully locked to objects for a clean technical feel. Camera moves are slow; fast moves turn screen-space hatching into noise.

## Production

This style follows the `hand-drawn-2d` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `storyboard`, `animatic`, `cleanup`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Run lines along the plane they describe, using curved strokes to show form. | `image.hatch`, `image.ink_flow`, `blender.lineart_svg`, `svg.render` | `image.palette_lock`: `image.palette_lock` reports ink and paper only (plus anti-alias) |
| `layout-bg` | For moving surfaces, keep hatch textures mapped on the model and vary tone while staying coherent in space and time. | as the base stage | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `key-animation` | Motion: locked marks, or re-drawn every 3 to 4 frames. Default: re-drawn on threes. | as the base stage | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `ink-paint` | Lay out boundaries, overlaps and big shadow shapes first, ink thick-and-thin contours, then build value with hatching. | `blender.render` | `measure.grade`: Tone preserved: mean ink coverage per region tracks the source luma (correlation at least 0.9); only two ... |
| `compositing` | First and last frames from the First render world on `glsl.render`, judged before the whole piece is made. | `glsl.render`, `sandbox.run`, `video.segment` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `edit` | hard cuts land on the planned cut times | as the base stage | `measure.cuts`: hard cuts land on the planned cut times |
| `sound` | Tempo and rhythm: 60 to 90 bpm, strict and formal, or a slow dance metre in three. | `music.midi`, `music.render`, `sound.design`, `sound.cues` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: None or Standard; the final picture is one ink on paper. | `measure.visual`, `blender.render`, `sandbox.run`, `svg.render` | `measure.visual`: `measure.visual` against the tonal source keeps the values within tolerance |

## Loop

**Look brief.** Pen-and-ink and engraving adds these lines to `src/look.md`, each with a value: sub-look. default, ink and paper colours. default, wobble, motion. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes pen-and-ink and engraving look right"}`; `docs_list {q: "what goes wrong with pen-and-ink and engraving"}`; `docs_list {q: "how do I check pen-and-ink and engraving is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Histogram test in `sandbox.run`: two peaks, under 10 percent mid values; Downscale the frame 8 times and compare with the downscaled tone render using `measure.visual`: the marks must reproduce the tone; Play 24 frames: marks must either hold for whole steps or stay fixed to the object. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: histogram test in `sandbox.run`: two peaks, under 10 percent mid values · 2 the full palette, line and light on that still, check: downscale the frame 8 times and compare with the downscaled tone render using `measure.visual`: the marks must reproduce the tone · 3 motion at the look's own cadence (lookup), check: play 24 frames: marks must either hold for whole steps or stay fixed to the object · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Histogram test in `sandbox.run`: two peaks, under 10 percent mid values.
- Downscale the frame 8 times and compare with the downscaled tone render using `measure.visual`: the marks must reproduce the tone.
- Play 24 frames: marks must either hold for whole steps or stay fixed to the object.
- Failure 1, grey mush: line spacing too small for the output size. Fix by raising spacing to at least 5 px and reducing tone steps.
- Failure 2, shower-door effect, where marks slide over moving objects: screen-space pattern with a moving camera. Fix with in-material hatching or stepped re-drawing.
- Failure 3, flat pattern fill: one hatch angle everywhere. Fix by rotating the angle by plane normal or using form-following lines.

## Not available yet

- Crosshatch: a Blender extension that sets up render passes and produces hatch files from them (`crosshatch.enable_passes`, `crosshatch.hatch_render`).
- VecBake: exports visible 3D shapes as vector SVG for clean contours.
- nijiGPen: offsets, boolean and hatch-fill operations on Grease Pencil strokes.
- Blender NPR branch build: line and shading nodes for non-photoreal rendering; a watch item until merged.
- Malt: an NPR render engine with line shaders; outside what blender.render runs today.
- For the Banknote engraving sub-look: today: `glsl.render`.
- For the Blueprint and technical line sub-look: Freestyle SVG Exporter, Section Toolbox (to add); today: `blender.render` with Freestyle or Line Art.
- For the Clear-line comic sub-look: Crosshatch, Croquis (to add); today: `blender.render` (passes) > `glsl.render`.
- For the Cross-hatching sub-look: Crosshatch (to add); today: `blender.render` (passes) > `glsl.render`.
- For the Stippling sub-look: today: `glsl.render` or `sandbox.run`.
- For the Woodcut and linocut sub-look: today: `blender.render` (passes) > `glsl.render`.
- For the grade: lutgen-rs (two-colour LUT); measure grade palette target.

Not verified for this page:

- No route here was rendered. The Crosshatch extension has one modal operator and may not run in background mode. Whether `glsl.render` accepts a rendered frame as a texture input must be read from `render_ops {op:"glsl.render"}` before planning; otherwise use `sandbox.run`. Freestyle cost on the workers is unknown.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: No tutorial read. Nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From shinyobjectz/raea/skills/blender/pack/blender-stylized-npr/SKILL.md (each skill file declares MIT; the repository itself states no licence, so nothing is copied here: our own words only).**
- **Agent loop**: write source (strokes as data, so hatching can be generated procedurally from a field: one stroke per hatch line, radius from tone), render, judge (`measure.trace` on line density per tone zone).

**From arjun988/blender-skills: manga-style, comic-book-style, noir-style (MIT).**
- **What they add** (short sheets): design in grey values first; screentone only on midtones; black-heavy frames are allowed; rotate the key light until face and hand separate. Use as look-brief prompts, not as technique.

**From JDhruv14/line-art-animation: line-art-animation (MIT).**
- **What it teaches**: Thin-pen line animation in SVG, with the faults reviewers rejected.
  - Pin the look before anything moves: pen weight, paper colour, figure proportions, one or two flat accent colours.
  - Build one figure or one corner first and look at it next to the reference; a whole set built at once comes out alike.
  - Rejected in practice: a walk that bobs on a sine wave; feet that slide; a gait sped up to fit; limbs drawn as closed tubes; ruler-straight lines; clothes that ignore the legs; interactions that feel like an interface; a page background that changes with the scene; props nobody asked for.
  - Motion: a gait function for walking and running, a spring or pendulum for anything attached or hanging, keyed poses for gestures. Never free sine waves on a figure.
  - Check frame by frame at zoom: a strip of frames for every moving thing; capture deterministically, then encode.
- **Operations**: `web.capture`, `web.snapshot`, `image.sheet`.
- **Agent loop**: define the look, write source, judge (zoomed frame strips; feet fixed during contact).
- **Does not transfer**: its library functions and reference files were not read.

## Sources

- https://www.youtube.com/watch?v=zO9FyUPv3v4 (comic shader with hatch and screen tone, transcript read)
- https://www.youtube.com/watch?v=cO4BDrdUHc0 (Freestyle, Line Art and inverted hull, search hit, not read)
- https://www.reddit.com/r/blender/comments/gzraiv/ and https://www.reddit.com/r/blender/comments/16vul9k/
- https://extensions.blender.org/add-ons/crosshatch/ (operators listed from the archive)
- Banknote engraving: https://www.youtube.com/watch?v=GLRDCn5UMOo
- Banknote engraving: https://www.youtube.com/watch?v=ee2UTRkAItY
- Blueprint and technical line: https://www.youtube.com/watch?v=jQqUQ5JOZjY
- Blueprint and technical line: https://www.youtube.com/watch?v=cO4BDrdUHc0
- Clear-line comic: https://www.youtube.com/watch?v=jlKNOirh66E
- Clear-line comic: https://www.youtube.com/watch?v=8qKLkDr09Pk
- Cross-hatching: https://www.youtube.com/watch?v=2ZR5XIjBmho
- Cross-hatching: https://www.youtube.com/watch?v=_qZ51VLE3AA
- Stippling: https://www.youtube.com/watch?v=Y0z5DHADF4M
- Stippling: https://www.youtube.com/watch?v=_Mocfqo2TbQ
- Woodcut and linocut: https://www.youtube.com/watch?v=yCyE91-D-KI
- Woodcut and linocut: https://www.youtube.com/watch?v=DWZMW8qBYy0
- Sound: https://en.wikipedia.org/wiki/Over_the_Garden_Wall
- **Practice restated from** https://github.com/shinyobjectz/raea (each skill file declares MIT) , https://github.com/arjun988/blender-skills (MIT)
- **Practice restated from** https://github.com/JDhruv14/line-art-animation (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `glsl.render` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/hatch.frag`) once · search: "Pen-and-ink and engraving", "pen and ink", "world.render.json"
2. **Fix the look** (write sub-look, wobble, motion to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `glsl.render` · world `world_change` · check: Histogram test in `sandbox.run`: two peaks, under 10 percent mid values · search: "ink drawing", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `glsl.render` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Cross-hatching", "Stippling"
4. **Lay out the assembly** (split `src/hatch.frag` into three fenced blocks, one per part, a blank line above and below each fence, each a pass-through) · ops `glsl.render` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "merged by lines"
5. **Build tone** on its own branch (its block of `src/hatch.frag`: the tone function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: Downscale the frame 8 times and compare with the downscaled tone render using `measure.visual`: the marks must reproduce the tone · search: "pen-and-ink tone"
6. **Build hatch** on its own branch (its block of `src/hatch.frag`: the hatch or stipple function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: Downscale the frame 8 times and compare with the downscaled tone render using `measure.visual`: the marks must reproduce the tone · search: "pen-and-ink hatch"
7. **Build paper** on its own branch (its block of `src/hatch.frag`: the paper and ink function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: Downscale the frame 8 times and compare with the downscaled tone render using `measure.visual`: the marks must reproduce the tone · search: "pen-and-ink paper"
8. **Assemble** (Assemble by merge below) · ops `glsl.render` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `svg.trace` · world `world_change` · check: every item under Checks, legible text included · search: "Pen-and-ink and engraving grade", "Pen-and-ink and engraving sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`tone` builds its block of `src/hatch.frag`; `hatch` builds its block of `src/hatch.frag`; `paper` builds its block of `src/hatch.frag` · merge order: tone, then hatch, then paper; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: each function sits between comment fences with a blank line around it; `main` is trunk's; a clash inside one is `take_ours` or `take_theirs` by the render. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Cross-hatching sub-look's values into `src/look.md`, take-b the Stippling values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
