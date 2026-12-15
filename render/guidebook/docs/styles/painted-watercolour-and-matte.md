---
name: painted-watercolour-and-matte
title: Painted, watercolour and matte
description: The frame is a painting: a flat picture treated as gouache, watercolour or oil, or a painted view used as a background and given depth by projection.
aliases: watercolour, watercolor, gouache, oil painting look, matte painting, painted background, storybook illustration, painting filter, ink wash, impasto, digital matte, 水彩风格, 油画风格, 绘景, wet paint, painted skies, painted backgrounds
not: Brush marks attached to moving 3D surfaces belong to Hand-painted 3D; pencil and marker line belongs to Hand-drawn sketch and doodle.
---

# Painted, watercolour and matte

The frame is a painting. Either a flat picture treated as paint (gouache, watercolour, oil) or a photo-real painted view used as a background and given depth by projection. It differs from "Hand-painted 3D" because the paint is made in picture space, then layered or projected.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Anime background painting.** Opaque gouache with clear brush shapes, saturated greens and blues, hard cloud edges, detail massed in the middle distance; characters are separate flat cels. Also called Ghibli background, poster colour background. Differs by: Opaque paint: no paper showing; cloud edges hard on the lit side; Greens and blues at 0.6 to 0.8 saturation, shadows shifted toward blue-violet; Detail massed in the middle distance; foreground simplified; Characters added as separate flat layers at lower contrast range than the background lights. Route: Today: image layers > `matte.render` or `web.capture` (pan) > `sandbox.run` (filter stack). Tell it apart by: Visible brush shapes larger than 6 px at 1080p; Shadow hue differs from light hue by at least 30 degrees; No outlines in the background.
- **Film matte painting with projection.** A photoreal painted plate projected on simple geometry, with a camera move under 3 % parallax; plate at twice output size; black level lifted with depth. Also called camera projection, 2. Differs by: Plate at twice output size; proxy geometry of 3 to 12 planes or boxes; Camera move under 3 % of frame width of parallax; Black level rises about 0.02 per depth layer; Grain added after the join, matched to the footage. Route: Today: `matte.render` > `blender.render` (projection) > `sandbox.run` (grade); `matte.render` tiers: clay to check geometry, fast for the move, lit for finals. Tell it apart by: Horizon within 2 px of the declared camera on first and last frame; No stretched texels wider than 3 px at any frame; Black level ordered by depth.
- **Footage turned to painting.** Live footage posterised to 5 to 7 values, edges darkened, paper overlaid; frame rate cut to 12 so filter flicker reads as hand work. Also called video to watercolor, paint filter on video. Differs by: Posterise to 5 to 7 values per channel after a 2 to 4 px blur; Output at 12 fps (each painted frame held twice); Edge darkening at 15 %; Paper overlay fixed in frame, not moving with the footage. Route: Today: `video.frames` > `sandbox.run` (filter per frame) > `media.transcode`. Tell it apart by: Frames identical in pairs; Luma histogram shows 5 to 7 peaks; Paper texture static across frames (difference under 1 %).
- **Oil and impasto.** Opaque strokes with a height map lit from one side at 10 to 20 % so ridges catch light; canvas weave under the paint; rich darks. Also called oil painting look, thick paint. Differs by: Stroke height map lit from the upper left at 10 to 20 % strength; Stroke width 8 to 24 px at 1080p, three passes from coarse to fine; Darks stay rich: black level 0.03 to 0.05; Canvas weave under thin paint only. Route: Today: `image.edit` or `sandbox.run` (stroke painter, relief) > `image.convert`. Tell it apart by: Relief highlights follow stroke direction; At least three distinct stroke sizes present; Black level under 0.05.
- **Storybook illustration.** Soft-edged shapes with visible pencil or crayon texture over flat paint, limited warm palette, vignette of bare paper around the scene, slow holds. Also called picture book style, children's book illustration. Differs by: Bare-paper vignette around the scene covering 15 to 30 % of the frame; Crayon or pencil texture over flat paint at 30 to 50 % opacity; Palette of 5 to 7 warm colours; Holds of 2 to 4 seconds with slow drift under 1 % per second. Route: Today: image layers > `web.capture` (parallax, 12 fps holds) > `mix.build`. Tell it apart by: Corners are paper colour; Palette adherence at least 85 % to 7 colours; Camera drift under 1 % of width per second.
- **Watercolour wash and ink bleed.** Transparent washes over white paper, pigment pooling at edges, reveals by a growing noise mask with a soft 8 to 16 px edge; paper texture multiplied at 20 to 30 %. Also called watercolor animation, ink bleed reveal. Differs by: Reveal mask from noise grown over 20 to 40 frames with a soft 8 to 16 px edge; Pigment edge: darken a 3 to 6 px band inside each shape by 15 %; Paper multiply 20 to 30 %; granulation noise at 5 %; Paper white left on at least 10 % of the frame. Route: Today: `web.capture` or `glsl.render` (mask reveal) > `mix.build`. Tell it apart by: Reveal edge is irregular: its outline length is at least 1.5 times a straight wipe; Edge band darker than interior; Paper white share at least 10 %.

## What makes it read

1. Depth is painted as atmosphere: with distance, contrast falls, blacks lift toward the sky colour and saturation drops. Far layer black level 0.25 to 0.40, near layer 0.02 to 0.05.
2. One light direction in every layer. The key azimuth is a declared number and every layer agrees within 15 degrees.
3. Perspective is exact: horizon and vanishing points of the painting agree with the camera within 2 px and 1 % of width.
4. Edges vary: hard on built forms, broken on foliage and cloud, lost in shadow.
5. Detail is rationed: fine detail only at the focal area; elsewhere large shapes.
6. A matte holds only at distance: anything nearer than about 5 m to a moving camera needs real geometry.
7. One texture over everything (paper tooth or grain), so layers from different sources sit together.
8. Watercolour only: nothing is brighter than the paper; edges darken slightly where pigment pools.

## Define the look first

- Sub-look: default gouache for animation backgrounds, matte painting for photo-real shots.
- Palette: default 12 to 20 mixed colours and one accent; matte paintings take the plate's palette.
- Light: default a low warm sun at a declared azimuth; write `key_azimuth_deg`.
- Camera: default locked or a slow push with under 0.1 m of travel; write lens, height and tilt before painting.
- Layers: default four (sky, far, mid, foreground) with their depths in metres.
- Texture: default paper at 6 % for watercolour and gouache; grain for matte paintings.
- Motion: default still painting with drifting sky and one moving element.

## Build it

### Matte painting

1. Write the camera first: lens, sensor, height, tilt, travel. Compute horizon row and vanishing points from it; never read them off the picture. When the painting starts from a photograph, take that camera from the photograph instead: `image.calibrate` (no marked lines; give `focal_px` when the lens is known) or `image.perspective` (from marked lines), and declare its horizon to `matte.render`.
2. Tear gap before painting: gap in px = f_px × B × (1/Z_near − 1/Z_far), with f_px = width / (2 tan(HFOV/2)) and B the camera travel. Paint each layer that many pixels past its edge.
3. Assemble the plate at 3840×2160 from sources with clear rights: a CC0 sky from the library (`library_search` kind hdri), own Cycles renders, public-domain paintings. Extend and fill behind layer edges with `image.inpaint`.
4. Split into four to seven RGBA layers by depth (`image.geometry` gives depth and a sky mask; `image.segment` cuts named objects).
5. Project: `matte.render` with the scene file (projection camera, one card per layer at `depth_m`, declared `horizon_y`, `vanishing_points`, `seams`, `key_azimuth_deg`), tier `clay` first, then `lit`. Its checks X01 to X06 score horizon, vanishing points, figure scale, feet and seams.
6. For a larger move: block rough geometry in Blender (a ground plane pulled up into the far masses, subdivided two or three levels so the projection does not stretch), map the picture with a UV Project modifier through the projection camera, emission shader at strength 1.
7. Grade depth per layer, then one grain over all.

### Gouache, watercolour and oil from a 3D render

1. Render flat: Standard view transform, warm key sun, cool shadowless fill, dark blue world (see Hand-painted 3D).
2. Gouache: Kuwahara node, anisotropic, size 5 to 8 at 1080p; palette LUT; paper overlay at 0.06.
3. Watercolour, in this order: Kuwahara (size 4); Displace by a blotchy noise texture (scale 3 to 5, displacement 4 to 8 px, masked to zero within 2 % of the frame border); Filter node set to Sobel into a Color Ramp to get thin edge lines, multiplied at 0.3 to 0.5; Kuwahara again (size 2); Mix Overlay with a paper texture at 0.15 to 0.25; multiply a high-contrast blotch map at 0.1 for uneven pigment. Lift the result so paper white is the maximum.
4. Oil: Kuwahara size 8 to 12 on the background, 3 to 4 at the focal area (mask by depth or object id), then a height-from-luma bump lit from the upper left at 10 % for impasto.
5. Stroke sizes are in pixels: multiply every size by output height / 1080.

### In a page or shader

For wet washes laid stroke by stroke drawn from stroke paths, `image.mypaint` paints with MyPaint's own brushes (`deevad/watercolor_glazing` or `deevad/watercolor_expressive`; an unknown name is refused with the list the image has): one stroke a path with pressure, the same strokes giving the same pixels, so a stroke-by-stroke reveal is the same file with more strokes each frame.

- Watercolour by stacked translucent polygons: draw each shape 30 to 60 times at 2 to 4 % opacity with its outline deformed by recursive midpoint jitter; canvas 2D in a HyperFrames page, captured with `web.capture` or `web.snapshot`.
- Kuwahara as a fragment shader in `glsl.render` (4 or 8 sectors, radius 4 to 8 px) over an input texture.

### On footage

Style a few key frames as paintings and carry them across the clip by patch-based propagation. That tool (EbSynth) has a patent warning and is not offered; today the route is the compositor filter chain applied per frame through `sandbox.run` with FFmpeg and a Python Kuwahara, which flickers unless the noise seed is held.

### Grade and finish

- **View transform:** Standard for gouache and watercolour. Matte paintings are display-referred plates: never push them through AgX a second time; match 3D to the plate.
- **Contrast:** Atmospheric: per layer, black level rises with depth (near 0.02 to 0.05, far 0.25 to 0.40) and contrast falls. Watercolour is high key: paper is the maximum.
- **Palette and saturation:** Saturation falls with distance (far layers 40 to 60 % of near). Gouache 12 to 20 colours. Watercolour low saturation, 0.2 to 0.4.
- **Texture and order:** Order: per-layer depth grade, join, harmonise inserted elements, then one paper tooth (6 %) or one grain over everything. Watercolour adds edge darkening and a blotch multiply at 0.1.
- **Measure:** Black level per layer monotonic with depth; declared key azimuth against shadows within 15 degrees; watercolour 99.5th percentile equals paper value.
- **Apply with:** `matte.render`, `blender.render` compositor (Kuwahara, Displace, Sobel filter, Mix), `image.edit`, `sandbox.run`.

### Sound

- **Palette:** Space and air: solo piano with the pedal down, soft strings, harp, a choir pad, distant bells. Long ambience beds (wind, water, a far town) carry more than effects do. Few spot effects; a brush or paper sound can mark a transition.
- **Tempo and rhythm:** 50 to 80 bpm or free time. Dissolves, not hits: music swells across a change rather than accenting it.
- **Mix and effects:** Long reverb (decay 2.5 to 4 s) with 30 to 60 ms pre-delay, slow attacks, low-pass ambience at 6 to 8 kHz so it sits behind. Very wide dynamic range; -18 to -16 LUFS. Avoid percussion.
- **Made with:** `music.midi` + `music.render` (the library's grand piano, strings), `sound.cues` ambience, `mix.build` room with `rt60_s` 3. Library: grand piano, incompetech ambient tracks, ambience.

### Operations and skills used today

`matte.render`, `image.inpaint`, `image.geometry`, `image.segment`, `image.edit`, `blender.render`, `blender.preview`, `web.capture`, `glsl.render`, `video.depth`, library HDRIs (1,015, CC0) and textures; skill `render-studio-assets-matte`.

### Worked source

A first-test source for this style is in `examples/common/grid/painted-watercolour-and-matte/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One washed landscape of three tones on paper, with wet edges, as a still.",
  "style": "Painted, watercolour and matte",
  "checks": [
    "paper shows through at the lightest places",
    "each wash has a darker rim",
    "the same seed gives the same picture"
  ],
  "op": "sandbox.run",
  "params": {
    "runtime": "python",
    "entry": "src/paint.py",
    "outputs": "declared",
    "paths": [
      "out/paint.png",
      "out/report.json"
    ]
  },
  "sources": [
    "src/look.md",
    "src/paint.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/paint.py`: paints three overlapping washes with Pillow and numpy from a fixed seed: soft-edged shapes, darker rims where a wash ends, a paper grain multiplied in, colour kept lighter than the paper only where nothing was painted.

**Pull.** `sandbox.run` with the recipe's parameters writes `out/paint.png`, `out/report.json`.
**Judge first.** read `out/report.json` for the seed and hash; `measure.visual` against the reference board.
**Worked source.** `examples/common/grid/painted-watercolour-and-matte/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

Painted backgrounds are still; life comes from a drifting sky (0.5 to 1 degree over the shot), one moving element and the camera. Characters over a painted background run on twos at 24 fps. Hold paper and blotch noise for two or three frames; never change it every frame. Camera: pans and tilts about the lens are free; trucks are limited by the tear gap.

## Production

This style follows the `hand-drawn-2d` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `storyboard`, `animatic`, `cleanup`, `edit`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Lay even washes of diluted pigment, and lift paint from damp areas to make highlights. | `sandbox.run`, `measure.visual`, `measure.layout` | `measure.visual`: `measure.visual` between frames shows no texture crawl |
| `layout-bg` | Camera: default locked or a slow push with under 0.1 m of travel; write lens, height and tilt before painting. | `measure.layout`, `measure.grade`, `matte.render` | `measure.layout`: Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least ... |
| `key-animation` | Keep the paint texture fixed to objects in motion, or boil it at a low rate. | as the base stage | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `ink-paint` | Light: default a low warm sun at a declared azimuth; write `key_azimuth_deg`. | `sandbox.run` | `measure.grade`: Black level per layer monotonic with depth; declared key azimuth against shadows within 15 degrees; ... |
| `compositing` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run`, `image.paint`, `image.watercolour`, `glsl.render` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `sound` | Tempo and rhythm: 50 to 80 bpm or free time. Dissolves, not hits: music swells across a change rather than accenting it. | `music.midi`, `music.render`, `sound.cues`, `mix.build` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: Standard for gouache and watercolour. Matte paintings are display-referred plates: never push them through AgX a second time; match 3D to the plate. | `measure.grade`, `media.verify`, `matte.render`, `blender.render` | `measure.grade`: paper white stays above the brief's value in reserved areas (`measure.grade`) |

## Loop

**Look brief.** Painted, watercolour and matte adds these lines to `src/look.md`, each with a value: sub-look, palette, light, camera, layers, texture, motion. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes painted, watercolour and matte look right"}`; `docs_list {q: "what goes wrong with painted, watercolour and matte"}`; `docs_list {q: "how do I check painted, watercolour and matte is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `matte.render` checks X01 to X06, and holes equal to 0 on every frame of the move; Atmosphere: black level per layer rises monotonically with depth (sample each layer's 2nd percentile luma); Light: declared key azimuth against the shadow direction in each layer, within 15 degrees. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: `matte.render` checks X01 to X06, and holes equal to 0 on every frame of the move · 2 the full palette, line and light on that still, check: atmosphere: black level per layer rises monotonically with depth (sample each layer's 2nd percentile luma) · 3 motion at the look's own cadence (lookup), check: light: declared key azimuth against the shadow direction in each layer, within 15 degrees · 4 texture, grade and finish (lookup), check: watercolour: 99.5th percentile luma equals the paper value; no pixel above it; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "painted-watercolour-and-matte"` on each still; it checks paper grain (`texture.grain` 0.5 to 8); soft washed edges (`tone.smooth_share` at least 30). A take that fails it does not read as this style, however its colours look.
- Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least 3 % of the frame's short side (32 px at 1080), facing the camera within 20 degrees and never crossed by line work, grain or a finish; `measure.layout` reads it back (`P01_read`).
- `matte.render` checks X01 to X06, and holes equal to 0 on every frame of the move.
- Atmosphere: black level per layer rises monotonically with depth (sample each layer's 2nd percentile luma).
- Light: declared key azimuth against the shadow direction in each layer, within 15 degrees.
- Watercolour: 99.5th percentile luma equals the paper value; no pixel above it.
- Common failures: (1) wrong perspective on one wall, the first thing viewers notice: recompute vanishing points from the camera and repaint to the guide lines; (2) a tear at a layer edge on the move: add overlap or shorten the travel; (3) filter flicker: hold seeds and scale filter sizes with resolution.
- `measure.text_match` does not read text: it scores how well a picture matches a described subject, and it fails frames that are mostly words unless `allow_text` is set. To check a title, use `measure.layout` on the page's SVG or trace (`expect` lists the strings; contrast and size are checked), or read pixels with tesseract in `sandbox.run`.
- `measure.visual` compares a candidate with a reference (SSIM, PSNR, Delta E, changed pixels). It has no palette or area-share reading: count palette adherence and shares with numpy in `sandbox.run`.

## Not available yet

- GeoCalib: reads focal length and horizon from a finished painting, so a painting can be checked against the camera.
- DBS_SceneProjection (method): camera projection onto proxy geometry as a recipe.
- Museum open-access picture sources: public-domain paintings as plate material.
- lutgen-rs: palette LUTs.
- painterPython (curved-stroke painter): a paint filter outside Blender; a Kuwahara filter is short enough to write in the script (the pykuwahara package was rejected).
- p5.brush: brush and wash drawing in a page.
- py360convert: turn library HDRIs into flat sky plates at a chosen lens.
- For the Anime background painting sub-look: To add: libmypaint and mypaint-brushes.
- For the Film matte painting with projection sub-look: To add: GeoCalib, FTW3DForge Image Projector (Blender extension).
- For the Footage turned to painting sub-look: To add: G'MIC.
- For the Oil and impasto sub-look: To add: PainterPython (Hertzmann curved strokes).
- For the Storybook illustration sub-look: To add: p5.brush.
- For the Watercolour wash and ink bleed sub-look: To add: p5.brush.
- For the grade: GeoCalib; libcom harmonise; lutgen-rs; measure grade.

Not verified for this page:

- All node values come from tutorials made in Blender 4.x at 1080p; nothing was rendered here.
- The watercolour chain's order follows one tutorial; the numeric strengths are my reading of what was shown.
- Whether `image.inpaint` holds up on fills wider than about 200 px.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: values come from tutorials for other tools; nothing was rendered.
- Sound: round-one record (articles); no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From klad-app/klad/docs/skill/drawing/SKILL.md (no clear licence: studied, nothing copied).**
- What it teaches that the painted sheets lack: the order in which a picture is planned, which is also an order of checks.
- 1. One sentence of purpose and one focal point.
- 2. Lights: where each is, how large (large gives soft shadow edges), its colour and strength.
- 3. How far light and shadow sit apart on a ten-step value scale: one or two steps under overcast, about three in sun, more for a single hard light.
- 4. A value plan of three or four flat values, one of which covers most of the frame; test four to nine tiny thumbnails in those values with no detail, and view each in grey, mirrored and upside down.
- 5. Then big masses, then form, then detail. Detail and the strongest contrast go to the focal point and fall away toward the edges and the distance.
- 6. Edges: mix sharp, soft and lost. Uniformly crisp edges are the mark of shapes typed in as coordinates.
- 7. Colour comes on top of values that already work. The strongest colour sits in the halftone next to the terminator, not in the highlight or the shadow. Distant forms flatten to one light value and one shadow value.
- Where it sits: define the look (value plan and thumbnails before any render), judge and compare (grey, mirrored, value count).

**From Maxime Heckel, "On Crafting Painterly Shaders" and the Codrops Susurrus article (no licence: cite only).**
- 1. Kuwahara: split the neighbourhood of a pixel into sectors, take the mean and variance of each, and output the mean of the sector with the lowest variance. Kernel size sets the brush size.
- 2. The anisotropic form reads the local direction from a structure tensor and stretches the kernel along it, so strokes follow edges.
- 3. Susurrus uses Kuwahara as its only post-process and builds the scene for it: simple forms, broad colour areas, reflective water.
- Where it sits: add complexity (one pass, after values are approved).
- Mapping: the Blender compositor Kuwahara node inside `blender.render` (classic and anisotropic), or a pass in `glsl.render`.

**From arjun988/blender-skills painterly-style (MIT, through the sickn33 mirror).**
- Four tenets for a painted look in Blender: soft terminators; pigment or paper overlays in the material or the compositor; little hard specular; compose like a canvas. Group a subject into three value masses and put the finest marks only at the focal point. Thin: it names no nodes or values; the Brushstroke Tools record in the toolkit sheet carries the method (flow curves need enough mesh resolution to interpolate, per its manual page).

**From https://www.youtube.com/watch?v=ua8CrGf6wP8 (cited; nothing copied).**
- **What it teaches**: A painting projected on rough geometry for a little parallax. LightArchitect, 481k views.
  - Show the painting as the camera's background image and match the camera's tilt to its perspective. Raise the camera's clip end (600 or more) so far geometry is not cut.
  - Model only the big shapes (ridges, a hill line) from a subdivided plane, pulling vertices in camera view; more vertices where the outline is detailed.
  - Material: emission with the painting as image texture. In camera view, select everything and unwrap by projecting from the view; the painting is now fixed to the geometry.
  - The sky goes on a separate plane far behind.
  - Use it only for the deep background and small camera moves. Near things are real 3D with their own light.
- **Operations**: `matte.render`, `blender.render`.
- **Agent loop**: write source, render, judge (the first frame equals the painting; a moved camera shows parallax between ridge and sky with no stretching).
- **Does not transfer**: nothing else.
- **Unverified**: `background_images` and `clip_end` exist; the project-from-view unwrap operator was not checked.

## Sources

- https://www.youtube.com/watch?v=ua8CrGf6wP8 (camera projection)
- https://www.youtube.com/watch?v=chfGe0aTDjs (watercolour compositing)
- https://www.youtube.com/watch?v=tbWBIT28Zts (anime background light and view)
- https://www.youtube.com/watch?v=5B6nfYUhIVQ (paint filter)
- https://www.tylerxhobbs.com/words/a-guide-to-simulating-watercolor-paint-with-generative-art
- https://www.reddit.com/r/vfx/comments/lieu0q/room_matte_painting/
- Anime background painting: https://www.youtube.com/watch?v=Hup0lsrY07I
- Anime background painting: https://www.youtube.com/watch?v=VXIvvG-RZ5w
- Film matte painting with projection: https://www.youtube.com/watch?v=ua8CrGf6wP8
- Film matte painting with projection: https://www.youtube.com/watch?v=KGwCSim_rFk
- Footage turned to painting: https://www.youtube.com/watch?v=DV9Qz0qy4qE
- Footage turned to painting: https://www.youtube.com/watch?v=f8CaaIK2f_E
- Oil and impasto: https://www.youtube.com/watch?v=6uaJ0L4E390
- Oil and impasto: https://www.youtube.com/watch?v=46fuMAR-vlA
- Storybook illustration: https://www.youtube.com/watch?v=mDqWHzppwJc
- Storybook illustration: https://www.youtube.com/watch?v=DI2_LErgilA
- Watercolour wash and ink bleed: https://www.youtube.com/watch?v=f8CaaIK2f_E
- Watercolour wash and ink bleed: https://www.youtube.com/watch?v=_qZ51VLE3AA
- Grade: https://www.youtube.com/watch?v=chfGe0aTDjs
- Grade: https://www.youtube.com/watch?v=ua8CrGf6wP8
- Grade: https://www.youtube.com/watch?v=tbWBIT28Zts
- Sound: https://en.wikipedia.org/wiki/Studio_Ghibli
- **Practice restated from** https://github.com/klad-app/klad (no clear licence) , https://github.com/arjun988/blender-skills (MIT)
- **Practice restated from** https://www.youtube.com/watch?v=ua8CrGf6wP8 (cited; nothing copied)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/paint.py`) once · search: "Painted, watercolour and matte", "watercolour", "world.render.json"
2. **Fix the look** (write sub-look, palette, light, camera, layers, texture, motion to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Signature: run `measure.grade` with `style: "painted-watercolour-and-matte"` on each still; it checks paper grain (`texture.grain` 0.5 to 8); soft washed edges (`tone.smooth_share` at least 30) · search: "watercolor", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Watercolour wash and ink bleed", "Oil and impasto"
4. **Lay out the assembly** (split `src/paint.py` into three fenced blocks, one per part, a blank line above and below each fence, each a pass-through) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "merged by lines"
5. **Build wash** on its own branch (its block of `src/paint.py`: the wash and edge darkening block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment` · world `world_branch`, `world_change` · check: `matte.render` checks X01 to X06, and holes equal to 0 on every frame of the move · search: "painted wash"
6. **Build ink** on its own branch (its block of `src/paint.py`: the ink line block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment` · world `world_branch`, `world_change` · check: `matte.render` checks X01 to X06, and holes equal to 0 on every frame of the move · search: "painted ink"
7. **Build paper** on its own branch (its block of `src/paint.py`: the paper texture block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment` · world `world_branch`, `world_change` · check: `matte.render` checks X01 to X06, and holes equal to 0 on every frame of the move · search: "painted paper"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.edit` · world `world_change` · check: every item under Checks, legible text included · search: "Painted, watercolour and matte grade", "Painted, watercolour and matte sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`wash` builds its block of `src/paint.py`; `ink` builds its block of `src/paint.py`; `paper` builds its block of `src/paint.py` · merge order: wash, then ink, then paper; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: each block sits between comment fences with a blank line around it; a clash is `take_ours` or `take_theirs` by the report. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Watercolour wash and ink bleed sub-look's values into `src/look.md`, take-b the Oil and impasto values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- https://github.com/mypaint/libmypaint (libmypaint, ISC) and https://github.com/mypaint/mypaint-brushes (CC0-1.0): the stroke brushes
