---
name: hand-drawn-sketch-and-doodle
title: Hand-drawn sketch and doodle
description: Pictures that look drawn by a person with pencil, charcoal, marker or whiteboard pen, with wobble, overshoot and a line that is redrawn as it moves.
aliases: hand drawn, sketch style, doodle, pencil sketch, whiteboard animation, whiteboard explainer, chalkboard, boiling line, rough animation, scribble, marker drawing, notebook doodle, 手绘风格, 涂鸦, 白板动画
not: Precise black hatching and stipple belong to Pen-and-ink and engraving; clean solid shapes belong to Flat vector.
---

# Hand-drawn sketch and doodle

Pictures that look drawn by a person with a pencil, charcoal, marker or whiteboard pen, with visible imperfection and a line that is redrawn as it moves. The appeal is the human hand: wobble, overshoot and unfinished construction lines are features.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Boiling line animation.** Clean shapes whose outlines are redrawn every 2 or 3 frames with 1 to 2 px displacement from three or four stored tracings. Also called line boil, wiggly lines, jitter animation. Differs by: Three or four stored tracings cycled every 2 or 3 frames; Displacement 1 to 2 px at 1080p, noise scale 20 to 40 px; Fills stay steady; only outlines boil; Stroke width 3 to 5 px with 20 % variation. Route: Today: `web.capture` (seeded turbulence per tracing) > `media.transcode`. Tell it apart by: Outline frames repeat with a period of 3 or 4 tracings; Interior fill pixels change by under 1 % between frames; Outline displacement at most 2 px.
- **Chalkboard.** Light chalk strokes with broken dusty texture on a dark green or black board, smudged erasures left visible, lines 4 to 8 px. Also called blackboard animation, chalk lettering. Differs by: Board colour dark green or black at luma 0.08 to 0.15; chalk at 0.8 to 0.9; Stroke broken by a grain mask so 20 to 40 % of each stroke is missing; Erased areas leave a smudge at 5 to 10 % brightness; Lines 4 to 8 px. Route: Today: `web.capture` (textured stroke mask) > `mix.build`. Tell it apart by: Ground darker than line (inverse of the style default); Stroke coverage broken: 20 to 40 % gaps; Smudge layer present after each erase.
- **Notebook and sticky-note doodle.** Ballpoint or felt-tip lines on ruled or dotted paper, highlighter fills at 40 % opacity, taped photos and arrows; common for channel kits and shorts. Also called notebook paper style, bullet journal. Differs by: Ruled lines every 28 to 34 px at 15 % opacity, or a dot grid; Highlighter fills at 40 % opacity, multiply blend; Ballpoint line 2 px, blue or black; Kit pieces delivered with alpha, paper only in full-frame pieces. Route: Today: `web.capture` (paper ground, SVG strokes) > `media.transcode` (alpha pieces). Tell it apart by: Ruled or dotted ground detected at a constant pitch; Highlighter never hides the text under it (contrast at least 4.5:1); Alpha pieces carry no paper.
- **Pencil test and rough animation.** Graphite lines with construction marks left in, paper grain, drawings on 2s, slight registration shift under 1 px, sometimes a peg-hole frame. Also called rough animation, pencil test. Differs by: Graphite line luma 0.25 to 0.4, construction lines at 30 % opacity; Drawings on 2s at 12 drawings a second; Registration shift under 1 px per drawing; Paper grain at 10 %; optional peg holes in the frame. Route: Today: `web.capture` or `blender.render` (Freestyle) > `sandbox.run` (paper, grain); In 3D, Freestyle lines with `thickness` 1.5 px over a white world give the line pass on either engine. Tell it apart by: Frames identical in pairs; No fill areas: ink coverage under 15 %; Line luma above 0.2.
- **Scribble fill and marker doodle.** Shapes filled by zigzag scribble at 45 degrees, stroke 3 to 6 px, overshooting the outline; used as overlays on footage or as full frames. Also called scribble animation, doodle overlays. Differs by: Zigzag fill at 45 degrees, spacing 6 to 10 px, overshooting outlines by 2 to 6 px; Marker colours at 85 % opacity so overlaps darken; Stroke 3 to 6 px with round caps; Over footage: anchored to a tracked subject, drift under 6 px. Route: Today: `svg.render` > `web.capture` > `sandbox.run` (composite over footage). Tell it apart by: Fill coverage 50 to 80 % inside shapes (paper shows through); Strokes cross the outline in at least a quarter of shapes; Overlay alpha clean on dark and light grounds.
- **Whiteboard explainer.** Black marker lines drawn on in order on a white ground, often with a hand; one accent colour; each drawing completes in 1 to 3 seconds, timed to the voice. Also called whiteboard animation, draw-my-life, hand drawing video. Differs by: Paths drawn in reading order with `stroke-dasharray` and `stroke-dashoffset`; 1 to 3 seconds per drawing; No boil: finished drawings hold still; Ground pure white (0.97 to 1.0); line near black, 3 to 4 px; One accent colour for under 10 % of strokes. Route: Today: `audio.speak` > `svg.render` > `web.capture` (ordered draw-on) > `mix.build`. Tell it apart by: Ink coverage only ever increases within a scene; Each drawing completes within 0.3 s of its narration cue; Ground luma at least 0.97.

## What makes it read

1. Line weight varies along a stroke: thinner at the ends, 30 to 60 % width variation along its length.
2. Lines overshoot corners by 2 to 6 px and closed shapes do not close perfectly.
3. No perfect geometry: circles are off by 2 to 4 % of radius, straight lines bow by 0.5 to 1.5 % of length.
4. The line boils: three different tracings of each drawing cycle while a pose is held. Two tracings read as a nervous shiver; three read as calm.
5. Fill and line are misregistered: the fill is offset 2 to 5 px or stops short of the outline.
6. Paper is present: a ground colour that is not pure white (about #F6F1E7) with tooth at 4 to 8 %.
7. Timing is on twos or threes; held poses still boil.
8. Draw-on follows drawing order: outline, then detail, then fill, at 600 to 1,200 px of path per second.

## Define the look first

- Tool: default soft pencil, line colour #2B2B2B, width 2.5 px at 1080p with 40 % variation.
- Roughness: default 1.0 on the rough.js scale (0 is clean, 2 is wild).
- Boil: default three tracings, each held two frames at 24 fps (a 12 fps drawing rate).
- Fill: default flat, 85 % opacity, offset 3 px down-right; or hachure at 45 degrees with a 6 px gap.
- Paper: default warm off-white with tooth; whiteboard variant pure white with faint marker ghosts.
- Camera: default locked; a "multiplane" slide of layers at most.
- Colour: default line plus one or two colours.

## Build it

### Cycles route

1. From 3D forms: Freestyle line rendering (works with Cycles) with thickness 2 px, a Thickness modifier "Along Stroke" for taper, and Geometry modifiers Perlin Noise 1D (frequency 10, amplitude 2 to 4, seed keyed every two frames) and Backbone Stretcher 3 to 6 px for overshoot.
2. Or Grease Pencil: the Line Art modifier makes strokes from meshes; add a Noise modifier (position 0.2 to 0.4, thickness 0.3, `step` 2 so the seed changes every two frames) and a Thickness modifier with a taper curve.
3. Fill: flat emission materials, Standard view transform; offset the fill pass by 3 px in the compositor.
4. Charcoal tone: render a grey-scale ambient occlusion or diffuse pass, multiply by a grain texture, and smear with a directional blur of 6 to 10 px.

### In a page or shader

For a sketch that draws itself line by line drawn from stroke paths, `image.mypaint` paints with MyPaint's own brushes (`ramon/Sketch_1` or `classic/pencil`; an unknown name is refused with the list the image has): one stroke a path with pressure, the same strokes giving the same pixels, so a stroke-by-stroke reveal is the same file with more strokes each frame.

This is the main route.
1. Author the drawing as SVG paths in drawing order (one path per stroke, grouped outline, detail, fill).
2. Roughen: rough.js (`roughness` 1 to 1.5, `bowing` 1, `strokeWidth` 2 to 3, `fillStyle` "hachure", `hachureGap` 6) or draw strokes with perfect-freehand (`size` 6, `thinning` 0.6, `smoothing` 0.5, `streamline` 0.4) for pressure-like weight.
3. Boil: generate three versions of every stroke with seeds s, s+1, s+2 and show version `floor(frame / 2) % 3`. Derive it from the HyperFrames seek time, never from a timer.
4. Cheaper boil for any artwork: an SVG filter of `feTurbulence` (baseFrequency 0.02 to 0.04, numOctaves 2, the `seed` stepped every two frames) into `feDisplacementMap` (scale 3 to 6).
5. Draw-on: set `stroke-dasharray` and `stroke-dashoffset` to the path length and reduce the offset at 600 to 1,200 px per second, strokes one after another; reveal fills only after their outline is complete.
6. Paper: a full-frame noise or library paper texture with `mix-blend-mode: multiply` at 6 %.
7. Render with `web.capture` at 24 fps; stills with `web.snapshot` or `svg.render`.

### On footage

Marker doodles over live action: track the subject (`video.segment` or `video.pose_track`), draw roughened outlines and scribbles in a HyperFrames page keyed to the track, and composite with `ffmpeg.run`. Step the doodle on twos even when the footage runs on ones.

### Grade and finish

- **View transform:** None: the page or Standard. Colours are display values.
- **Contrast:** Line against paper is the contrast: line luma 0.10 to 0.20, paper 0.92 to 0.96, never pure black on pure white.
- **Palette and saturation:** Line colour plus one or two flat colours; saturation of fills 0.4 to 0.6; warm off-white paper (#F6F1E7).
- **Texture and order:** Paper tooth multiplied at 4 to 8 %, held for two frames with the line boil. Pencil and charcoal get a slight smudge (directional blur 6 to 10 px on the tone layer only). No bloom, no vignette beyond a faint paper edge.
- **Measure:** Paper value and line value in range; boil present (three line states cycling); colours limited to the declared set.
- **Apply with:** `web.capture`, `svg.render`, `blender.render` (Freestyle, Standard), `ffmpeg.run` for compositing over footage.

### Sound

- **Palette:** The sound of the drawing tool is the lead: pencil scratch, marker squeak, chalk, paper slide, an eraser rub. Music is light and unhurried: ukulele, whistling, hand claps, a soft upright piano, brushed drums. For whiteboard explainers, the voice leads and everything else is quiet.
- **Tempo and rhythm:** 95 to 120 bpm. Scratch sounds last exactly as long as each line takes to draw.
- **Mix and effects:** Close and dry. Band-pass the pencil sound to 1.5 to 6 kHz and keep it 12 to 15 dB under a narrator. Loop the scratch with random start points so it never repeats audibly. -16 LUFS.
- **Made with:** `sound.design` (filtered noise shaped by the stroke's speed), `sound.patch`, `music.midi` + `music.render` (upright piano, plucked VCSL), `mix.build` with ducking under voice.

### Operations and skills used today

`web.capture`, `web.snapshot`, `svg.render`, `svg.trace` (turn a raster drawing into paths), `blender.render`, `video.segment`, `video.pose_track`, `ffmpeg.run`, `lottie.render`; library paper textures.

### Worked source

A first-test source for this style is in `examples/common/grid/hand-drawn-sketch-and-doodle/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "A wobbly hand-drawn circle and arrow draw on and boil on twos, two seconds.",
  "style": "Hand-drawn sketch and doodle",
  "checks": [
    "strokes change shape every second frame, not every frame",
    "the drawing is complete by 1.5 s",
    "two captures are identical"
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

- `index.html`: an inline SVG whose strokes are jittered by a seeded noise that changes every second frame, drawn on with a dash offset; a paper-coloured ground; everything a function of the capture's seek time.
- `src/look.md`: the look brief.

**Pull.** `web.capture` with the recipe's parameters writes `out/capture.mp4`, its length set by the page's own `data-duration` (2 seconds here).
**Judge first.** `image.sheet` of `video.frames` at frames 10, 11 and 12 (10 equals 11, 12 differs); `measure.visual` between two captures.
**Worked source.** `examples/common/grid/hand-drawn-sketch-and-doodle/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

24 fps output with drawings on twos (12 per second); threes for a looser feel. Poses are held and snapped, with one or two in-betweens. A held pose never freezes: keep the boil or add a blink. Easing is simple: fast out, slow in. The camera is locked; movement comes from redrawing. Whiteboard pieces time each drawing to the narration sentence it illustrates.

## Production

This style follows the `hand-drawn-2d` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `storyboard`, `animatic`, `cleanup`, `ink-paint`, `edit`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Control one roughness value for jitter of line ends and curve points; higher values look looser. | `web.capture`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `layout-bg` | Camera: default locked; a "multiplane" slide of layers at most. | as the base stage | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `key-animation` | Draw ellipses and curves as one continuous loose motion, letting ends overshoot slightly. | `svg.strokes`, `web.capture`, `measure.visual` | `measure.visual`: `measure.visual` between draw-on frames shows only added strokes |
| `compositing` | First and last frames from the First render world on `web.capture`, judged before the whole piece is made. | `web.capture`, `image.mypaint`, `video.segment`, `video.pose_track` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `sound` | Tempo and rhythm: 95 to 120 bpm. Scratch sounds last exactly as long as each line takes to draw. | `sound.design`, `sound.patch`, `music.midi`, `music.render` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: None: the page or Standard. Colours are display values. | `web.capture`, `svg.render`, `blender.render`, `ffmpeg.run` | `measure.grade`: Paper value and line value in range; boil present (three line states cycling); colours limited to the ... |

## Loop

**Look brief.** Hand-drawn sketch and doodle adds these lines to `src/look.md`, each with a value: tool, roughness, boil, fill, paper, camera, colour. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes hand-drawn sketch and doodle look right"}`; `docs_list {q: "what goes wrong with hand-drawn sketch and doodle"}`; `docs_list {q: "how do I check hand-drawn sketch and doodle is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Boil present: across six consecutive frames of a held pose, three distinct line images repeat (frame difference non-zero every second frame, about 1 to 3 % of line pixels changed); Line variation: skeletonise a frame and measure stroke width along paths; coefficient of variation at least 0.25; Draw order: in a draw-on, fill pixels of a shape appear only after 95 % of its outline pixels. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: boil present: across six consecutive frames of a held pose, three distinct line images repeat (frame difference non-zero every second frame, about 1 to 3 % of line pixels changed) · 2 the full palette, line and light on that still, check: line variation: skeletonise a frame and measure stroke width along paths; coefficient of variation at least 0.25 · 3 motion at the look's own cadence (lookup), check: draw order: in a draw-on, fill pixels of a shape appear only after 95 % of its outline pixels · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: hatching and doodles stay a letter height clear of the words.
- Boil present: across six consecutive frames of a held pose, three distinct line images repeat (frame difference non-zero every second frame, about 1 to 3 % of line pixels changed).
- Line variation: skeletonise a frame and measure stroke width along paths; coefficient of variation at least 0.25.
- Draw order: in a draw-on, fill pixels of a shape appear only after 95 % of its outline pixels.
- Common failures: (1) lines look like a vector font because weight is constant: add taper and variation; (2) boil on ones reads as television static: hold each tracing two frames and keep the jitter under 4 px; (3) paths reveal in file order: sort strokes into drawing order before animating.
- `measure.text_match` does not read text: it scores how well a picture matches a described subject, and it fails frames that are mostly words unless `allow_text` is set. To check a title, use `measure.layout` on the page's SVG or trace (`expect` lists the strings; contrast and size are checked), or read pixels with tesseract in `sandbox.run`.
- `measure.visual` compares a candidate with a reference (SSIM, PSNR, Delta E, changed pixels). It has no palette or area-share reading: count palette adherence and shares with numpy in `sandbox.run`.

## Not available yet

- svg2roughjs (MIT): sketchy rendering of any SVG; it wraps rough.js. Rough.js itself (MIT) is in the image as `vendor/rough.js` for web pages; its stray from the true line is measured at bake.
- perfect-freehand: pressure-like stroke outlines.
- Vivus or anidoodle: ordered draw-on of SVG paths.
- vpype: sort and merge paths into drawing order.
- p5.brush: pencil, charcoal and marker brushes with hatching.
- libmypaint and mypaint-brushes: real brush dynamics (charcoal, pencil) by script.
- For the Boiling line animation sub-look: To add: svg2roughjs, perfect-freehand.
- For the Chalkboard sub-look: To add: libmypaint and mypaint-brushes.
- For the Notebook and sticky-note doodle sub-look: To add: svg2roughjs, perfect-freehand.
- For the Pencil test and rough animation sub-look: To add: libmypaint and mypaint-brushes.
- For the Scribble fill and marker doodle sub-look: To add: anidoodle, svg2roughjs.
- For the Whiteboard explainer sub-look: To add: Vivus, svgpathtools.
- For the grade: p5.brush; lutgen-rs for a two-colour look; library paper textures.

Not verified for this page:

- Grease Pencil Line Art and Noise modifiers inside `blender.render` (Cycles only); Freestyle is the safer route.
- rough.js and perfect-freehand values are library defaults adjusted by judgement, not from a rendered test.
- The three-tracing rule comes from one animation lesson.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: The tutorial covers the boil, not colour; values are general practice. Nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From IshaanKalra2103/creative-skills/skills/hand-drawn-canvas-animation/SKILL.md (MIT).**
- What it teaches: hand-drawn as a property of both the marks and the movement, made in code with no 3D and no video model.
- 1. Draw whole poses as strokes; design keys and breakdowns before any rig. A rig may guide construction and contacts, but the final drawing carries the pose.
- 2. Exposure is a decision: hold drawings on twos or threes on purpose, with an exposure sheet per shot, instead of interpolating every frame.
- 3. Strokes must be stable: the same seed gives the same line, so a held drawing does not swim unless a "boil" is asked for.
- 4. A film that mixes looks plans why the material changes and what carries through the change before any style sample is drawn.
- 5. Deliver an HTML film with local modules and an offline MP4.
- Where it sits: define the look (keys and exposure), write source, render.
- Mapping: `web.capture` renders the Canvas 2D film frame by frame; `svg.render` for authored shapes; `measure.motion` can confirm the held exposures.
- Does not transfer: its own engine files (read only the skill page; the references were not fetched).

**From IshaanKalra2103/creative-skills/skills/ink-abstraction/SKILL.md (MIT).**
- 1. A subject is data, not stage code: closed polygons for parts in a unit box, a shade field `shade(x, y)` from 0 to 1 that sets hatch density and where solid black sits (threshold about 0.55), open strokes for details, and one anchor feature that survives every level of abstraction.
- 2. Rules of the look: one ink on warm grey paper, no gradients on marks; every mark wobbles; outlines are drawn one to three times with later passes lighter.
- 3. Layout comes from a seeded generator; only the jitter re-seeds on a boil, so marks shimmer but never jump.
- 4. Judge from a rendered picture, never from code: the silhouette must read at thumbnail size, and solid black must sit on the dark parts only.
- Where it sits: write source, render, judge.

## Sources

- https://www.youtube.com/watch?v=it3PGEcaobk
- https://www.reddit.com/comments/1soym04 , https://www.reddit.com/comments/1utzd3l , https://www.reddit.com/comments/1t5me7j
- https://github.com/maxwellito/vivus , https://github.com/alexgreensh/anidoodle , https://github.com/abey79/vpype
- https://github.com/acamposuribe/p5.brush
- Boiling line animation: https://www.youtube.com/watch?v=I8-MwiPuzlI
- Boiling line animation: https://www.youtube.com/watch?v=pJvtTKn2ko0
- Chalkboard: https://www.youtube.com/watch?v=ZbgacvbADlk
- Chalkboard: https://www.youtube.com/watch?v=-Be0qYh0WNI
- Notebook and sticky-note doodle: https://www.youtube.com/watch?v=b0JesMPdeIk
- Notebook and sticky-note doodle: https://www.youtube.com/watch?v=I8-MwiPuzlI
- Pencil test and rough animation: https://www.youtube.com/watch?v=9ytf-Ujpr9g
- Pencil test and rough animation: https://www.youtube.com/watch?v=Iq5VnJ2c-eY
- Scribble fill and marker doodle: https://www.youtube.com/watch?v=a1cbVjVoMNc
- Scribble fill and marker doodle: https://www.youtube.com/watch?v=ZbgacvbADlk
- Whiteboard explainer: https://www.youtube.com/watch?v=-Be0qYh0WNI
- Whiteboard explainer: https://www.youtube.com/watch?v=f_3TlIfgXqI
- Grade: https://www.youtube.com/watch?v=it3PGEcaobk
- Grade: https://www.reddit.com/comments/1soym04
- Sound: https://en.wikipedia.org/wiki/Whiteboard_animation
- **Practice restated from** https://github.com/IshaanKalra2103/creative-skills (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Hand-drawn sketch and doodle", "hand drawn", "world.render.json"
2. **Fix the look** (write tool, roughness, boil, fill, paper, camera, colour to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: Boil present: across six consecutive frames of a held pose, three distinct line images repeat (frame difference non-zero every second frame, about 1 to 3 % of line pixels changed) · search: "sketch style", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Boiling line animation", "Whiteboard explainer"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/lines.js`, `src/parts/fills.js`, `src/parts/words.js`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build lines** on its own branch (`src/parts/lines.js`: the drawn lines and their boil; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.trace`, `lottie.render` · world `world_branch`, `world_change` · check: Line variation: skeletonise a frame and measure stroke width along paths; coefficient of variation at least 0.25 · search: "hand-drawn sketch lines"
6. **Build fills** on its own branch (`src/parts/fills.js`: scribble fills; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.trace`, `lottie.render` · world `world_branch`, `world_change` · check: Line variation: skeletonise a frame and measure stroke width along paths; coefficient of variation at least 0.25 · search: "hand-drawn sketch fills"
7. **Build words** on its own branch (`src/parts/words.js`: hand-lettered words; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.trace`, `lottie.render` · world `world_branch`, `world_change` · check: Line variation: skeletonise a frame and measure stroke width along paths; coefficient of variation at least 0.25 · search: "hand-drawn sketch words"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `ffmpeg.run` · world `world_change` · check: every item under Checks, legible text included · search: "Hand-drawn sketch and doodle grade", "Hand-drawn sketch and doodle sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`lines` builds `src/parts/lines.js`; `fills` builds `src/parts/fills.js`; `words` builds `src/parts/words.js` · merge order: lines, then fills, then words; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: paper colour, line width and boil rate are trunk's `src/look.md`; a both-side clash in `index.html` is `take_both` in layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Boiling line animation sub-look's values into `src/look.md`, take-b the Whiteboard explainer values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- https://github.com/mypaint/libmypaint (libmypaint, ISC) and https://github.com/mypaint/mypaint-brushes (CC0-1.0): the stroke brushes
