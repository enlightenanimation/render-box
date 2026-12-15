---
name: motion-graphics
title: Motion graphics
description: Designed shapes, type, icons and data that move to carry a message, in the broadcast and brand-film look: grids, bold colour, layered transitions and choreographed timing.
aliases: motion design, mograph, 2d motion graphics, after effects style, shape animation, broadcast graphics, animated transitions, liquid motion, shape morph, brand film graphics, logo animation style, 动态图形, 动效设计
not: Static-feeling solid shapes belong to Flat vector; words alone belong to Kinetic typography; 3D soft bodies and studio materials belong to Abstract 3D motion design.
---

# Motion graphics

Designed shapes, type, icons and data that move to carry a message, with no camera filming a world. As a style it means the broadcast and brand-film look: grids, bold colour, layered transitions and choreographed timing.

Narrow definition: a piece belongs in this style when its subject is the choreography itself, meaning abstract or brand shapes, bars, lines and transitions timed to a beat, with strong easing and carried cuts. Against its three neighbours:
- Flat vector is a drawing style: illustrated things (people, objects, icons, diagrams) in solid colour. If the frame shows a recognisable drawn subject and would still read as a still, it is Flat vector, however well it moves.
- Kinetic typography is where the words are the picture. If removing the text leaves nothing, it is Kinetic typography; if text is a label or one beat among shapes, it stays here.
- Abstract 3D motion design is modelled, lit and rendered form (spheres, ribbons, glass, particles in depth). If the look needs light and material, it goes there; this style is flat or 2.5D layers.
Test for an agent: no characters, no data story, no lit 3D, and text under half of the screen time means Motion graphics.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Apple-style product motion.** Dark or white ground, large type, slow scale-ins of 1.2 s with long settle, soft glows, device shots. Also called apple keynote style, clean tech promo. Differs by: Ground pure black or off-white; one product or UI at a time; Type 8 to 12% of frame height, tight tracking, weight 600; Scale-ins from 1.08 to 1.0 over 1.2 s with a long settle; cross-dissolves of 0.4 s; Soft glow behind the subject at 20 to 30% opacity; Cuts on the beat of a sparse track. Route: `web.capture` > `mix.build`; Blender for device shots: Cycles route (today) with a three-light studio; EEVEE route (GPU machines, being built) with `scene.eevee.use_raytracing` on for screen reflections. Tell it apart by: No more than one text block per scene (`measure.layout`); Average shot length 1.5 to 3 s (`measure.cuts`); Against Kinetic typography: product images hold the frame as long as the words.
- **Broadcast package.** Bars, tickers and name straps on a safe-area grid, one signature move, text as data. Also called lower thirds, news graphics, sports graphics. Differs by: Safe area 5% title, 10% action; Lower third height 12 to 16% of frame, in from the left in 0.4 s, out in 0.3 s; Text is data: name and role fields, longest case tested; One signature move reused across bug, strap, full-screen and transition; Deliver each element with alpha and a contact sheet. Route: `web.capture` > `media.transcode` (alpha) > `image.sheet`. Tell it apart by: `measure.layout`: text inside the safe area at the longest name; Every element shares the palette (colour count 6 or fewer); Against Transition pack: elements sit over footage for seconds.
- **Liquid motion.** Shapes join and split like drops: blur then threshold (blur 10 px, contrast step), trailing drops on every move. Also called liquid animation, blob transitions, gooey. Differs by: SVG goo: `feGaussianBlur` stdDeviation 10, then `feColorMatrix` alpha row `0 0 0 20 -10`; Drops trail the main shape by 3 to 6 frames and rejoin; Moves overshoot 10 to 15% and settle in 0.3 s; Two or three flat colours; no gradients; In a shader: smooth minimum of circle distances, k 0.1 to 0.3. Route: `web.capture` (SVG goo filter) or `glsl.render`. Tell it apart by: Shapes merge: connected-region count drops during a join; Edges stay crisp (the threshold removes blur); Against Shape morph: shapes split and merge, not one-to-one.
- **Narrow sense: abstract shape animation.** Abstract shapes and rhythm with no characters or data. Also called motion design reel style, 2d mograph. Differs by: No characters, data or lit 3D; text under half of screen time; Scenes of 1.5 to 3 s joined by a carried shape; Easing with strong contrast: 80% of the move in the first 30% of the time; Secondary motion on every hit (2 to 4 small accents); Beat grid from the track. Route: `web.capture`; Blender, if 3D turns are needed: Cycles route (today) with emission materials, orthographic camera, Standard view transform; EEVEE route (GPU machines, being built) the same scene with engine `BLENDER_EEVEE` and `scene.eevee.taa_render_samples` 8 to 16. Tell it apart by: `measure.cuts`: cuts land within 2 frames of beats; No face or figure detected in stills; Against Geometric abstract flat: free composition, not a fixed grid.
- **Shape burst and accent pack.** Short radial bursts, lines and rings of 0.3 to 0.5 s used as accents on hits. Also called shape elements, pop accents, cartoon fx. Differs by: Bursts of 8 to 16 lines or dots around a point, radius 0 to 120 px in 0.3 to 0.5 s; Stroke trims from both ends (dash offset animation); One or two colours per element; Delivered with alpha at 1080 square; A pack is 12 to 24 elements sharing stroke width. Route: `web.capture` > `media.transcode` (alpha). Tell it apart by: Each clip starts and ends fully transparent; Duration under 1 s; Against Transition pack: never covers the frame.
- **Shape morph.** One shape becomes the next between scenes; 0.4 to 0.6 s, overshoot 5%. Also called morphing shapes, morph transition. Differs by: Resample both outlines to the same point count before interpolating; 0.4 to 0.6 s per morph with 5% overshoot; Rotate the start index to minimise travel; Hold each shape at least 0.5 s; Colour changes over the same time as the shape. Route: `web.capture`. Tell it apart by: Mid-morph frame has one connected region; No self-crossing at the midpoint (area stays between both shapes' areas); Against Liquid motion: one shape in, one shape out.
- **Transition pack.** Full-frame wipes that cover at the midpoint, 0.5 to 1 s, delivered with alpha. Also called transitions, stingers, wipes. Differs by: Length 0.5 to 1 s; the frame is fully covered at the midpoint for 1 to 2 frames; Three to five layers offset by 2 frames each; Direction matches the cut's motion; Delivered with alpha, plus a matte; Shader transitions take two inputs and a progress value from 0 to 1. Route: `web.capture` or `glsl.render` > `media.transcode` (alpha). Tell it apart by: Midpoint frame alpha is 100% everywhere; First and last frames are fully transparent; Against Shape burst: full-frame cover.

## What makes it read

1. A layout grid (12 columns, 5% outer margin) that every element snaps to at rest.
2. One easing family across the piece, and no linear moves.
3. Offset timing: siblings start 40 to 80 ms apart, never together.
4. Each scene has one focal element at least 3 times the area of anything else.
5. Transitions carry something across the cut: a colour, a shape or a direction of travel.
6. Motion happens on the music or narration beat; landings sit within one frame of a beat.
7. Secondary motion follows the main move by 2 to 4 frames (trails, bursts, a settle).
8. Two type sizes on screen at most, with a ratio of at least 2.5 to 1.

## Define the look first

- Palette: default one dark ground, one light ink, one saturated accent, one support tint.
- Line: 4 px strokes with round caps, or none.
- Light: none. Depth by overlap and by 8 to 16 px shadows at 20% black if wanted.
- Camera: a virtual 2D camera (one parent group). Default moves: push in 4% over a scene, whip pan between scenes.
- Motion: default expo out for entrances (500 ms), cubic in-out for travel (700 ms), back out with 1.4 overshoot for accents.
- Texture: none, or 3% grain added in the grade.
- Tempo: find the beat grid first with `score.from_cuts` or beat detection in `sandbox.run` (`beat_this` is in the image).

## Build it

### Cycles route

For 3D motion design see the Abstract 3D motion design style. For flat motion graphics in Blender use emission materials, an orthographic camera and Geometry Nodes instancing; render with the Standard view transform. That is the Cycles route and works today on any machine.

EEVEE route (GPU machines, being built): the same scene with engine `BLENDER_EEVEE`. Emission-only materials need no lights or ray tracing, so set `scene.eevee.taa_render_samples` to 8 to 16 for clean edges and leave shadows off. There is no Bloom setting in this EEVEE; glow, if wanted, is added in the compositor or the page. It suits flat work because frames cost a fraction of a Cycles frame.

### In a page

1. Write a `plan.json` first: scenes with start, length, focal element, entrance, exit and the beat each lands on.
2. Build one HyperFrames composition per scene (`data-composition-src`), each with its own seekable timeline, so scenes can be re-timed without touching each other.
3. Use SVG for shapes and type, canvas for particles and trails. A burst is 8 to 16 short lines on a circle, growing from radius 0 to 60 px while their length shrinks to 0, over 400 ms.
4. Whip transition: translate the scene group by 120% of the width in 8 frames with cubic in, cut, then bring the next scene from the opposite side with cubic out. Add a stretch of 110% along the travel on the middle 2 frames instead of motion blur.
5. Shared-shape transition: scale the accent circle from its resting size until it covers the frame (about 12 frames), swap scenes under it, then shrink it into an element of the next scene.
6. `web.snapshot` items at each scene's rest frame, then one `web.capture`.

### In a shader

Use for full-frame backgrounds and wipes: animated gradients, noise fields, grids and SDF shapes in one fragment shader (`mainImage` with `iTime`). The op takes one shader with no textures, so it cannot wipe between two rendered clips today; composite with `ffmpeg.run` (`xfade`) instead.

### In Manim

Use for maths, graphs and diagrams where objects transform into each other (`Transform`, `ReplacementTransform`, `LaggedStart` with `lag_ratio` 0.1).

### On footage

Lower thirds and callouts are rendered with alpha (a page with a transparent ground captured as a PNG sequence through `web.snapshot` items or ProRes 4444 through `media.transcode`) and laid over the clip with `ffmpeg.run` overlay.

### Grade and finish

- **View transform:** None for page-built pieces; AgX or Khronos neutral for 3D elements, matched to the flat colours afterwards.
- **Contrast:** High, clean. Dark-mode pieces sit on 0.03 to 0.06 grounds, not pure black, to avoid banding and smear.
- **Palette and saturation:** Brand palette by role; accent on the moving thing. Saturation 0.5 to 0.8.
- **Texture and order:** Light: soft glow on accents (blur and screen at 10 to 20 %), subtle vignette, 2 to 4 % grain to stop gradient banding, motion blur from the renderer. Chromatic aberration only as a short accent on transitions.
- **Measure:** Brand colours within Delta E 2 on flat areas; gradients free of banding after encode; text contrast at least 4.5:1.
- **Apply with:** `web.capture`, `lottie.render`, `blender.render`, `sandbox.run` with FFmpeg `noise`, `media.transcode`.

### Sound

- **Palette:** A quiet environment bed first, then details. Whooshes as long as each move, clicks and pops for appearances, thumps for landings, risers into scene changes, one sub drop for the logo. Pick each sound by the object's material and size: a soft thump for a large soft shape, a short quiet tick for small metal ones. Music: clean electronic, plucks, pads, sidechained bass, tight drums.
- **Tempo and rhythm:** 100 to 125 bpm, bars meeting scene changes. The loudest instant of each effect sits on the frame where the move lands.
- **Mix and effects:** Cover low, mid and high so the whole feels full; pull the bed down under the details; crossfade clip edges. Effects 6 to 10 dB under music, tuned to its key. -14 LUFS.
- **Made with:** `score.from_cuts`, `sound.design`, `music.midi` + `music.render`, `mix.build` profile social. Library: ambience for the bed.

### Operations and skills used today

`web.capture`, `web.snapshot`, `glsl.render`, `manim.render`, `lottie.render`, `svg.render`, `ffmpeg.run`, `media.concat`, `measure.cuts`, `measure.layout`, `score.from_cuts`; hosted GSAP; library fonts, icons, sound effects; skills `render-box-pages`, `render-box-web-motion-libraries`, `render-box-glsl`, `render-box-manim`.

### Worked source

A first-test source for this style is in `examples/common/grid/motion-graphics/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "Two shapes and a label enter with eased moves, hold and leave, two seconds.",
  "style": "Motion graphics",
  "checks": [
    "60 frames, and two captures are identical",
    "no element travels more than a third of the frame in one move",
    "the label holds for at least 1 s"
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

- `index.html`: an inline SVG with a circle, a bar and a short label; enter with cubic-bezier(0.16, 1, 0.3, 1) over 0.4 s, hold, exit in half the time; every value a function of the capture's seek time.
- `src/look.md`: the look brief.

**Pull.** `web.capture` with the recipe's parameters writes `out/capture.mp4`, its length set by the page's own `data-duration` (2 seconds here).
**Judge first.** `measure.motion` or frame differences for the move times; `measure.layout` on a `web.snapshot` at 1.0 s.
**Worked source.** `examples/common/grid/motion-graphics/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

30 fps for broadcast and social, 24 for film-flavoured work, 60 only for UI demos. On ones. Entrances 300 to 600 ms, exits 200 to 300 ms (exits are faster than entrances). Holds of 1 to 2 seconds between moves. Camera never stops completely inside a scene: keep a 2 to 4% drift.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Palette: default one dark ground, one light ink, one saturated accent, one support tint. | `score.from_cuts`, `sandbox.run`, `measure.layout`, `blender.render` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `animation` | Camera: a virtual 2D camera (one parent group). Default moves: push in 4% over a scene, whip pan between scenes. | `measure.layout`, `lottie.render`, `measure.motion`, `media.verify` | `measure.layout`: Snapshot at each rest frame, then check that the focal element's bounding box is inside the grid margins ... |
| `sound` | Tempo and rhythm: 100 to 125 bpm, bars meeting scene changes. The loudest instant of each effect sits on the frame where the move lands. | `score.from_cuts`, `sound.design`, `music.midi`, `music.render` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `deliver` | View transform: None for page-built pieces; AgX or Khronos neutral for 3D elements, matched to the flat colours afterwards. | `web.capture`, `lottie.render`, `blender.render`, `sandbox.run` | `measure.grade`: Brand colours within Delta E 2 on flat areas; gradients free of banding after encode; text contrast at least ... |

## Loop

**Look brief.** Motion graphics adds these lines to `src/look.md`, each with a value: palette, line, light, camera, motion, texture, tempo. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes motion graphics look right"}`; `docs_list {q: "what goes wrong with motion graphics"}`; `docs_list {q: "how do I check motion graphics is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.cuts` against the planned scene changes: every cut within one frame of plan; Compare landing frames with the beat list: at least 80% of accents within one frame of a beat; Snapshot at each rest frame, then check that the focal element's bounding box is inside the grid margins (`measure.layout` for SVG pages). Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: `measure.cuts` against the planned scene changes: every cut within one frame of plan · 2 the full palette, line and light on that still, check: compare landing frames with the beat list: at least 80% of accents within one frame of a beat · 3 motion at the look's own cadence (lookup), check: snapshot at each rest frame, then check that the focal element's bounding box is inside the grid margins (`measure.layout` for SVG pages) · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- `measure.cuts` against the planned scene changes: every cut within one frame of plan.
- Compare landing frames with the beat list: at least 80% of accents within one frame of a beat.
- Snapshot at each rest frame, then check that the focal element's bounding box is inside the grid margins (`measure.layout` for SVG pages).

Common failures:
- Everything moves at once: add stagger and reduce simultaneous movers to three.
- Floaty timing: shorten durations by a third and steepen the ease.
- Transitions that are plain fades: replace with a shared shape, a directional wipe or a match on position.

## Not available yet

- GL Transitions: 100 or more shader transitions between two clips, once `glsl.render` accepts textures.
- Revideo: a scene graph with generators, good for long timed pieces.
- flubber: shape morphs.
- mo.js: ready burst and swirl shapes with custom easing paths.
- Bang Motion and motion-skills: design plans and opener structures to fold into the skill.
- Movis: Python layer compositing with keyframes for footage-heavy pieces.
- Vizzu: chart state changes.
- For the Apple-style product motion sub-look: Bang Motion.
- For the Broadcast package sub-look: Bang Motion.
- For the Liquid motion sub-look: wgpu-shadertoy.
- For the Narrow sense: abstract shape animation sub-look: mo.js, motion-skills (and kinetic-typography-skills).
- For the Shape burst and accent pack sub-look: mo.js.
- For the Shape morph sub-look: flubber.
- For the Transition pack sub-look: GL Transitions, wgpu-shadertoy.
- For the grade: lutgen-rs; measure grade with palette targets.

Not verified for this page:

- No frame was rendered for this page. Transition timings come from tutorial practice for After Effects and were converted to frames, not tested in a page. Beat-landing tolerance is a working rule, not a measured threshold.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: No motion-graphics grading tutorial was read; values are general practice. Nothing was rendered.
- Sound: tutorial transcript. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From iart-ai/motion-skills/skills/animation-principles (MIT).**
- **What it teaches**:
  - Easing by intent, with exact curves: enter `cubic-bezier(0.16,1,0.3,1)` 300 to 500 ms; exit `cubic-bezier(0.7,0,0.84,0)` 200 to 300 ms; move on screen `cubic-bezier(0.65,0,0.35,1)` 300 to 400 ms; branded pop with overshoot `cubic-bezier(0.34,1.56,0.64,1)` 400 to 600 ms.
  - Duration scales with distance and size: a 20 px icon move and an 800 px panel move must not share a duration.
  - Stagger: cap the whole reveal of a group at about 600 to 800 ms; if count times offset exceeds it, shrink the offset.
  - No element travels more than about a third of the screen without an intermediate keyframe or a scale or opacity change.
  - Anticipation: a counter-move of 60 to 120 ms (scale to 0.95) before a pop.
  - With audio, impact keyframes land on the beat: at 120 BPM a beat is 500 ms, an eighth-note grid 250 ms.
  - Three layers of motion (hero, support, texture): only the hero gets the big move.
- **Agent loop**: define the look (the easing table is part of the look), and judge (`measure.motion` can test durations and travel).
- **Does not transfer**: Spring physics advice is for interruptible live interfaces; captured films use duration and easing.

**From charlie947/motion-graphics-skills/skills/motion-effects (MIT).**
- **What it teaches**:
  - Ask four things first: which effect, the real content (words and numbers), the size (1080x1080, 1080x1350, 1080x1920 or 1920x1080), and loop or hold.
  - One clock: every frame is computed from time alone, and the page exposes `window.seek(seconds)` that draws that exact frame in any order.
  - Loop contract: 8 seconds; move from 0.0 to 2.2, hold to 6.6, return by 8.0; `seek(0)` and `seek(8)` draw the same frame. Hold mode plays once and stays on the finished frame (for use under a voice).
  - Autoplay in a browser, but stop the clock when the address ends in `?render`, so the exporter drives `seek`.
  - Real content only; sample numbers carry a visible "example" label on every frame.
  - The effect fills the frame at the chosen size, not a small tile in an empty canvas.
  - Check three frames (0, 1 and 2.2 s): all must differ, or part of the effect is not running. Load every font explicitly before frame 0, or the first frame paints in a fallback face.
- **Agent loop**: write source (the seek contract), render, judge (the three-frame difference test and loop-closure test).
- **Does not transfer**: Their GIF and reel export steps: ours are `web.capture` and `image.convert`. `web.capture` does not call a page `window.seek`: the page draws from the capture's own seek time and its `data-duration` sets the length. Keep the one-clock rule, drop the `?render` switch.

**From whaleyxbt/claude-motion: motion-design (MIT).**
- **What it teaches**: Taste numbers from one shipped piece, usable in any page we capture.
  - One timeline file holds every beat as a named time in seconds; picture and sound both read it, so a retime is one edit. No start time is typed inside a component. Everything is a pure function of the frame: no CSS transitions, no unseeded random, no clock.
  - Easing: arrive with cubic-bezier(0.16, 1, 0.3, 1); leave with (0.6, 0, 0.9, 0.35); move between two states with (0.65, 0, 0.35, 1); a value that lands uses (0.55, 0, 0.2, 1.12). Linear only for continuous motion.
  - Springs (damping / stiffness / mass): default 14 / 140 / 0.8; heavy 15 to 20 / 140 to 240 / 0.6 to 1; a control snapping to a step 12 / 190 / 0.75; a pop 9 to 11 / 200 to 230 / 0.7; one elastic accent (8 / 200) a video.
  - Timing: stagger words about 0.09 s, list items 0.2 to 0.25 s, dots 0.06 s; a word reveal about 0.8 s; an exit takes half an entrance (0.35 to 0.55 s against 0.7 to 1.25 s); the next scene starts drawing before the last has left; typing 0.035 s a character.
  - Reading hold after a state settles: at least 1 s for a short phrase, 0.25 s more for each word past three, at least 2 s for the final line.
  - Type: three families at most; display about 138 px on a 1080 canvas with tracking -0.02em; one accent word a line; mono labels in capitals with 0.2 to 0.24em spacing.
- **Operations**: `web.capture`.
- **Agent loop**: write source, judge (holds measured against the reading rule).
- **Does not transfer**: its helper names belong to its own Remotion project.

## Sources

- https://www.youtube.com/watch?v=Cz-GcIITNrs (ten principles of motion design, transcript read)
- https://www.reddit.com/r/MotionDesign/top/?t=year (top of the year, read through the wrapper)
- https://github.com/gl-transitions/gl-transitions , https://github.com/bangtutorial/bang-motion , https://github.com/mojs/mojs
- Apple-style product motion: https://www.youtube.com/watch?v=5j4HmfgPCDI
- Broadcast package: https://videohive.net/category/after-effects-project-files/broadcast-packages
- Liquid motion: https://www.youtube.com/watch?v=Pq7BEhiHcKU
- Liquid motion: https://www.youtube.com/watch?v=O5wq9DsQ_Lc
- Narrow sense: abstract shape animation: https://www.youtube.com/watch?v=Q_ROGVLc4TA
- Narrow sense: abstract shape animation: https://www.youtube.com/watch?v=o_l3NiAtoKo
- Shape burst and accent pack: https://www.youtube.com/watch?v=M9mqqg1Q0qA
- Shape burst and accent pack: https://github.com/mojs/mojs
- Shape morph: https://www.youtube.com/watch?v=n24aTp1-jK4
- Shape morph: https://github.com/veltman/flubber
- Transition pack: https://github.com/gl-transitions/gl-transitions
- Grade: https://www.youtube.com/watch?v=RdAEf6A7WwQ
- Sound: https://www.youtube.com/watch?v=VsO9PjTa0b0
- **Practice restated from** https://github.com/iart-ai/motion-skills (MIT)
- **Practice restated from** https://github.com/charlie947/motion-graphics-skills (MIT)
- **Practice restated from** https://github.com/whaleyxbt/claude-motion (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 3: animation segments, merged in order).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Motion graphics", "motion design", "world.render.json"
2. **Fix the look** (write palette, line, light, camera, motion, texture, tempo to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: `measure.cuts` against the planned scene changes: every cut within one frame of plan · search: "mograph", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Shape morph", "Liquid motion"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/seg01.js`, `src/parts/seg02.js`, `src/parts/seg03.js`, `src/cut.json` with each segment's frame range and start frame; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build seg-01** on its own branch (`src/parts/seg01.js`: the open; rendered alone with the trunk's op and params) · ops `web.capture`, `lottie.render` · world `world_branch`, `world_change` · check: Compare landing frames with the beat list: at least 80% of accents within one frame of a beat · search: "motion graphics seg 01"
6. **Build seg-02** on its own branch (`src/parts/seg02.js`: the middle; rendered alone with the trunk's op and params) · ops `web.capture`, `lottie.render` · world `world_branch`, `world_change` · check: Compare landing frames with the beat list: at least 80% of accents within one frame of a beat · search: "motion graphics seg 02"
7. **Build seg-03** on its own branch (`src/parts/seg03.js`: the end card; rendered alone with the trunk's op and params) · ops `web.capture`, `lottie.render` · world `world_branch`, `world_change` · check: Compare landing frames with the beat list: at least 80% of accents within one frame of a beat · search: "motion graphics seg 03"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.cuts`, `measure.layout`, `score.from_cuts` · world `world_change` · check: every item under Checks, legible text included · search: "Motion graphics grade", "Motion graphics sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`seg-01` builds `src/parts/seg01.js`; `seg-02` builds `src/parts/seg02.js`; `seg-03` builds `src/parts/seg03.js` · merge order: segments in timeline order, 01, 02, 03; check each cut; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: timings are trunk's `src/cut.json`; a segment needing more time asks, trunk changes the cut. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Shape morph sub-look's values into `src/look.md`, take-b the Liquid motion values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
## Hand-drawn from clean vector art (svg2roughjs)

Draw the art as clean SVG, then load `vendor/svg2roughjs.umd.min.js` in a `web.capture` page and redraw it with `new svg2roughjs.Svg2Roughjs(target, svg2roughjs.OutputType.SVG)`, a fixed `seed` and a `roughConfig` (`roughness` about 1 to 2, `fillStyle: 'hachure'`), then `await sketch()`. Keep the seed fixed across the seek or the strokes boil; change it every few frames on purpose for a boiling-line look. Source: https://github.com/fskpf/svg2roughjs (MIT).
