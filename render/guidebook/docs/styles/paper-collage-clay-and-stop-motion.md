---
name: paper-collage-clay-and-stop-motion
title: Paper, collage, clay and stop-motion
description: Pictures that look built by hand on a tabletop and photographed one frame at a time, in clay, paper, felt or cut photographs.
aliases: stop motion, stop-motion, claymation, clay animation, paper cut, collage animation, felt animation, cardboard craft, pop-up book, mixed media collage, handmade look, 定格动画, 黏土动画, 剪纸风格, lego, brick animation, magazine cutouts, torn magazine
not: A flat puppet pinned at joints with no tabletop materials belongs to 2D cut-out and rigged puppet; smooth plastic toys belong to Stylized 3D.
---

# Paper, collage, clay and stop-motion

Pictures that look built by hand on a tabletop and photographed one frame at a time. The viewer should believe in real materials (clay, paper, felt, cut photographs) and in hands moving them between frames.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Cardboard craft.** Corrugated edge visible on cut sides, flat brown base with printed or painted faces, tape and fold lines, hard-edged shapes. Also called cardboard, corrugated, box craft. Differs by: Sheet thickness 3 to 5 mm with a corrugated wave texture on cut sides; Base colour brown with printed faces; Fold lines as shallow grooves; tape strips. Route: Cycles (works today): `blender.render` at 128 samples; EEVEE (GPU machines, being built): fine. Tell it apart by: Cut edges show corrugation; All shapes are developable (flat panels folded); Colour stays in browns plus print.
- **Claymation.** Fingerprint displacement in object space, slightly uneven forms, Subsurface Weight 0.1, animation on twos, mesh jitter every held frame, light flicker 2 to 3 %. Also called clay stop motion, plasticine, clay shader. Differs by: Displacement from a fingerprint texture in object coordinates, strength 0.5 to 2 mm; Subsurface Weight 0.1; roughness 0.5 to 0.7; On twos: `FModifierStepped` with `frame_step` 2; motion blur off; Mesh jitter and key light flicker 2 to 3 % per held frame. Route: Cycles (works today): `blender.render` at 128 samples; EEVEE (GPU machines, being built): weaker for fine displacement; use for previews. Tell it apart by: Frames come in identical pairs; Surface texture changes slightly between holds; No motion blur anywhere.
- **Felt and wool.** Short fuzz of 2 to 5 mm fibres from hair or geometry nodes, soft rim light to catch it, matte colours, stitched seams. Also called needle felt, fuzzy, felted. Differs by: Fuzz: hair curves or instanced fibres 2 to 5 mm long, random direction; Principled Hair or Sheen Weight 0.5 to 1; Rim light to catch fibres; matte colours. Route: Cycles (works today): `blender.render` at 256 samples (hair is slow); EEVEE (GPU machines, being built): hair draws as strips; acceptable. Tell it apart by: Silhouette has a soft fibre halo; No specular highlights; Seams visible as stitches.
- **Layered paper cut.** Flat shapes 1 to 4 mm thick, spaced 1 to 3 cm, fibre texture, soft shadows between layers, camera move limited to parallax. Also called paper cutout, paper layers, shadow box. Differs by: Shapes 1 to 4 mm thick, layers 1 to 3 cm apart; Fibre noise in roughness and a 0.1 mm bump; Soft key from above-left so each layer casts onto the next; Camera moves only sideways for parallax. Route: Cycles (works today): `blender.render` at 128 samples; EEVEE (GPU machines, being built): jittered soft shadows give the layer shadows cheaply. Tell it apart by: Each layer casts a visible shadow on the one behind; Edges are clean cuts with slight thickness visible; At least four depth layers.
- **Mixed-media collage.** Photo cut-outs with white torn or scissor edges, halftone print texture, paper grounds, jerky moves at 8 to 12 fps, drop shadows offset 4 to 8 px. Also called collage animation, cut-out photos, magazine collage. Differs by: Cut-outs with a white border 2 to 6 px and rough edge; Halftone or photocopy texture on photos; 8 to 12 fps with position jitter 1 to 3 px; Drop shadows offset 4 to 8 px. Route: Cycles (works today): `web.capture` of a page with layered images, or `blender.render` with image planes; EEVEE (GPU machines, being built): not needed. Tell it apart by: Every cut-out has a visible paper edge; Motion is stepped; At least three different paper textures.
- **Pop-up book.** Pages hinge open 0 to 180 degrees and flat pieces rise on folded tabs; everything is planar paper with fold lines. Also called pop-up, paper engineering, book opening. Differs by: Pages hinge 0 to 180 degrees over 24 to 48 frames; Pop-up pieces are flat cards on hinged tabs driven by the page angle; Paper thickness 0.3 to 1 mm; fold lines visible. Route: Cycles (works today): `blender.render` at 128 samples; EEVEE (GPU machines, being built): fine. Tell it apart by: Pieces stay flat (no bending); Pieces are fully folded at 0 degrees; Fold lines visible at hinges.

## What makes it read

1. Stepped time: new poses every 2 frames at 24 fps (12 poses a second), sometimes every 3. Nothing interpolates between poses.
2. No motion blur.
3. The surface changes a little on every new pose (clay boil, paper shift, fibre re-seed) and never between poses.
4. Material shows its making: fingerprints and lumps on clay, fibre and cut edges on paper, dot screens and white borders on collage.
5. Real thickness and small scale: paper 0.2 to 0.5 mm with layers 2 to 10 mm apart; shadows are soft and close.
6. Tabletop light and lens: small warm lamps, shallow macro focus.
7. Small errors are kept: slight position jitter of 0.5 to 2 px, uneven edges, a visible seam.

## Define the look first

- Material: clay, paper, collage, felt. Default: clay.
- Step: twos or threes. Default: twos.
- Boil amount: how much the surface changes per pose. Default: small (displacement 2 percent of object size).
- Palette: clay and paper come in a limited set of stock colours. Default: 6 saturated colours plus white.
- Set: tabletop with backdrop, or flat lay shot from above. Default: tabletop for clay, flat lay for collage.
- Camera: locked, or stepped moves. Default: locked.

## Build it

### Cycles route

Cycles only; all of this is ordinary geometry, modifiers and Principled materials, so it renders today.

Clay:
1. Shape: primitives with a Subdivision Surface modifier at 2 levels, joined roughly; no sharp edges.
2. Boil: a Displace modifier after subdivision, a cloud or Musgrave-type texture, strength about 0.02, texture coordinates set to Object with an empty as the object. Key the empty's location or rotation with constant interpolation on every held pose.
3. Material: Principled BSDF, roughness 0.6 to 0.8, subsurface 0.05 to 0.1. Fingerprints: a Magic Texture (scale about 10) or a fingerprint image through a Color Ramp into a Bump node at low strength (0.1 to 0.3) and small distance. A second noise through a Color Ramp masks where prints appear; a third adds faint colour mottling.
4. Chatter: key the print texture's Mapping rotation every 2 frames with about four values, constant interpolation, and a Cycles modifier on the curve so it repeats.

Paper:
1. Each sheet is a grid of about 50 by 50 vertices; cut shapes come from low-resolution curves filled to faces.
2. Extrude by 0.001 to 0.01 units and offset by half the thickness; Smooth by Angle keeps faces flat.
3. A curl control bends pieces around a radius, clamped near 0.9 of the length so the base stays attached.
4. Material: roughness 0.9, a fine fibre bump (from `material.synth` or noise at high scale), slight translucency for thin paper. Stack layers 2 to 10 mm apart and light softly from above.

Felt: short hair curves over the mesh (length 1 to 3 mm at scale, high count), re-seeded on each step.

Timing: build animation normally, then convert. Either set keys to constant interpolation, or add a Stepped modifier to every animation curve with step 2 (3 for a choppier feel). Turn motion blur off. Light with two or three small area lights at 2,700 to 3,500 K and use a 50 to 100 mm lens at f/2.8 to f/5.6.

### EEVEE route (GPU machines, being built)

Flat paper layers render well in EEVEE; set `use_shadow_jitter = True` on the key for soft layer shadows and `taa_render_samples` 32. Clay with subsurface and displacement is better left on Cycles (`displacement_method` on the material is honoured by both, but fine fingerprints need true displacement). Stepped keys are engine-independent. Set `scene.render.engine = "BLENDER_EEVEE"` (the only EEVEE name in 5.3; `BLENDER_EEVEE_NEXT` is gone). Quality is `scene.eevee.taa_render_samples` (16 to 64). There is no Bloom setting (`use_bloom` does not exist): use the compositor Glare node with Type set to Bloom. Ambient occlusion and screen-space reflection switches are gone too; `scene.eevee.use_raytracing` with `ray_tracing_method` `SCREEN` or `PROBE` replaces them. Shadows are per light (`light.use_shadow`, `use_shadow_jitter`, `shadow_jitter_overblur`) and per object (`visible_shadow`), with `scene.eevee.use_shadows`, `shadow_ray_count` and `shadow_step_count` for the scene. Materials choose `surface_render_method` `DITHERED` or `BLENDED`, and `use_backface_culling`. The Cycles route above stays the one that works today and on CPU machines. Names confirmed in `rna_scene.cc`, `rna_material.cc` and `rna_light.cc` of the 5.3 release source; not rendered.

### In a page or shader

Collage and flat paper work well as layered images in a page rendered by `web.capture`:
1. Cut subjects out with `image.remove_background` or `image.cutout`; add a 3 to 6 px white border and a soft drop shadow (offset 4 to 8 px, blur 6 to 12 px).
2. Rough edges with an SVG filter: `feTurbulence` (base frequency 0.02 to 0.05) into `feDisplacementMap` (scale 4 to 10).
3. Halftone: a dot-screen CSS mask or a `glsl.render` pass; paper grain as a multiply overlay.
4. Step all animation: CSS `steps()` timing or a frame counter that updates every second frame; add 0.5 to 2 px random offset and up to 1 degree rotation per step.
`puppet.render` moves layered cut-out characters. The index holds a method for compositing stop-motion from transparent asset sheets.

### On footage

`ffmpeg.run`: drop to 12 fps and hold each frame twice, remove motion blur where possible, add slight per-frame position jitter and a paper or grain overlay. `video.segment` cuts a person out to become a collage piece.

### Notes that hold on every route

- Exact names: held keys are `keyframe_points[i].interpolation = "CONSTANT"` or an `FModifierStepped` with `frame_step = 2`; wobble is an `FModifierNoise` (`strength`, `scale`); motion blur off is `scene.render.use_motion_blur = False`; the Displace modifier takes a legacy texture (types `CLOUDS` and `MUSGRAVE` both exist) with `texture_coords = "OBJECT"`.

### Grade and finish

- **View transform:** AgX for clay and photographed-miniature looks; Standard for flat cut paper.
- **Contrast:** Table-top lighting: a key, a paper-bounce fill and a back light, camera on the shadow side. Blacks 0.04 to 0.08. Real contact shadows between layers.
- **Palette and saturation:** Material colours: paper stock, felt, clay. Saturation 0.35 to 0.6. Collage mixes halftone grey photos with flat coloured paper.
- **Texture and order:** Fine sensor-like grain at 0.15, slight exposure flicker of ±1 % per frame (real sets flicker; keep it small and seeded), shallow depth of field, tiny frame-to-frame jitter. Visible paper fibre or fingerprints belong in materials. No bloom.
- **Measure:** Flicker amplitude within ±0.01 mean luma; animation held on twos (frame difference zero on alternate frames for the subject); shadows present under every layer.
- **Apply with:** `blender.render` (AgX, Defocus), `sandbox.run` (FFmpeg `exposure` with a seeded per-frame sequence, `noise`), `web.capture` for paper layers.

### Sound

- **Palette:** Handmade sound, performed in sync with the picture: paper rustle and tear, card taps, tape peel, scissor snips, clay squish, wooden knocks. Music is small and toy-like: glockenspiel, kalimba, ukulele, toy piano, hand claps, a tuba or clarinet for humour.
- **Tempo and rhythm:** 90 to 120 bpm. The picture steps on twos or threes, so place each sound on the exact frame a pose changes.
- **Mix and effects:** Dry and close, as if recorded at a desk. Record or build several takes of each repeated sound and never paste one copy many times; small variation is what makes it feel alive. Layer sources for big events. -14 to -16 LUFS.
- **Made with:** `sound.design`, `foley.events`, `music.midi` + `music.render` (VCSL glockenspiel, kalimba), `mix.build`. Library: effects collections for paper and cloth, VCSL.

### Operations and skills used today

`blender.render`, `blender.preview`, `puppet.render`, `web.capture`, `image.remove_background`, `image.cutout`, `material.synth`, `glsl.render`, `ffmpeg.run`.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "Three cut-paper cards stand on a paper ground and pop on twos, 12 frames.",
  "style": "Paper, collage, clay and stop-motion",
  "checks": [
    "no specular highlight in any frame",
    "motion changes every second frame only",
    "under 1 percent of pixels are clipped"
  ],
  "op": "blender.preview",
  "params": {
    "script": "src/scene.py",
    "frame_start": 1,
    "frame_end": 12,
    "samples": 8
  },
  "sources": [
    "src/look.md",
    "src/scene.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/scene.py`: clears the startup scene, then adds three flat shapes with 2 percent thickness and a matte paper material (roughness 1, no specular), a low side key with soft coloured shadows, a long lens looking down, and keys each card's hinge rotation with constant interpolation every second frame.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** `image.sheet` of frames 1 to 6 (pairs equal); clipped-pixel share in `sandbox.run`.

## Motion

24 fps delivery. Characters on twos, slow or large actions on threes, quick accents on ones. Holds of 6 to 12 frames between actions. No easing curves: spacing between poses does the easing. Camera moves, when used, step with the animation.

## Production

This style follows the `stop-motion` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `storyboard`, `animatic`, `rig-removal`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Decide the technique: puppet, cut-out, clay, object or pixilation. | `blender.preview` | `measure.grade`: Flicker amplitude within ±0.01 mean luma; animation held on twos (frame difference zero on alternate frames ... |
| `fabrication` | Build paper layers with real edges and drop shadows (`image.torn_edge`); rig cut-outs with `puppet.from_layers`. | `image.torn_edge`, `puppet.from_layers` | `blender.check`: closed meshes, applied scale and no missing textures |
| `shoot` | Set the camera height, distance and framing once and keep it, the characters and objects consistent from frame to frame. | `blender.preview`, `media.verify`, `web.capture`, `ffmpeg.run` | `media.verify`: `media.verify` fps and duration |
| `edit` | **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes ... | `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `sound` | Tempo and rhythm: 90 to 120 bpm. The picture steps on twos or threes, so place each sound on the exact frame a pose changes. | `sound.design`, `foley.events`, `music.midi`, `music.render` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: AgX for clay and photographed-miniature looks; Standard for flat cut paper. | `measure.visual`, `blender.render`, `sandbox.run`, `web.capture` | `measure.visual`: `measure.visual` of a static piece shows only the declared jitter |

## Loop

**Look brief.** Paper, collage, clay and stop-motion adds these lines to `src/look.md`, each with a value: material, step, boil amount, palette, set, camera. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes paper, collage, clay and stop-motion look right"}`; `docs_list {q: "what goes wrong with paper, collage, clay and stop-motion"}`; `docs_list {q: "how do I check paper, collage, clay and stop-motion is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Difference consecutive frames in `sandbox.run`: with twos, every second difference must be zero inside the subject; Confirm motion blur is off (scene.render.use_motion_blur false) and the output frame rate is 24; Compare two held poses: the surface texture must differ slightly. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: difference consecutive frames in `sandbox.run`: with twos, every second difference must be zero inside the subject · 2 the full palette, line and light on that still, check: confirm motion blur is off (scene.render.use_motion_blur false) and the output frame rate is 24 · 3 motion at the look's own cadence (lookup), check: compare two held poses: the surface texture must differ slightly · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: words cut from paper of a colour 3:1 from what they sit on.
- Difference consecutive frames in `sandbox.run`: with twos, every second difference must be zero inside the subject.
- Confirm motion blur is off (`scene.render.use_motion_blur` false) and the output frame rate is 24.
- Compare two held poses: the surface texture must differ slightly.
- Failure 1, smooth computer motion: interpolation left on Bezier. Fix with constant keys or the stepped modifier.
- Failure 2, plastic not clay: roughness too low and no bump. Fix by raising roughness and adding prints and lumps.
- Failure 3, boil is distracting: displacement too strong or changing every frame. Fix by lowering strength to 0.01 to 0.02 and changing it only on new poses.

## Not available yet

- Stepped Animation: turns smooth keys into steps on twos, threes or fours (`anim.stepped_bake`).
- Stop Motion Animator: applies stepped timing and jitter in one operator.
- Keymesh: a new mesh per frame, for true replacement animation of mouths and shapes.
- OnTwos Retimer: retimes existing animation onto twos.
- Origa and Export Paper Model: paper folding and unfolded patterns.
- nodebpy or Geometry Script: paper-cut generators as source.
- For the Cardboard craft sub-look: Export Paper Model (to add); today: `blender.render`.
- For the Claymation sub-look: Stepped Animation, Keymesh, Stop Motion Style Animator (to add); today: `blender.render`.
- For the Felt and wool sub-look: today: `blender.render`.
- For the Layered paper cut sub-look: Export Paper Model (to add); today: `blender.render`.
- For the Mixed-media collage sub-look: today: `web.capture` (page) or `blender.render`.
- For the Pop-up book sub-look: Export Paper Model (to add); today: `blender.render`.
- For the grade: film finish step (grain, flicker with seeds); measure grade flicker statistic.

Not verified for this page:

- Tutorial values were spoken for Blender 4.x; the Musgrave texture was merged into the Noise Texture in later versions, so the node name differs on 5.3. The felt recipe is rebuilt from a paid tool's tutorial without that tool. None of the extensions has run in the worker image.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: The tutorial is about real stop-motion lighting and avoiding flicker; the flicker amount to add back is my figure. Nothing was rendered.
- Sound: tutorial transcript (foley performed to picture, variation, layering). Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From arjun988/blender-skills: stop-motion-craft-style (MIT).**
- **What it teaches** (a short sheet): four sub-looks (claymation, paper craft, felt or plush, wooden puppet); five cues: visible seams or fingerprints kept subtle, real craft materials, slight irregularity of form, practical-light feel, stepped motion (animate on twos); one test: a clay cup tipping over on twos with fingerprints staying attached to the surface (that is, the fingerprint texture must be in object space, not screen or world space).
- **Agent loop**: define the look (sub-look named first) and judge (`measure.motion`: held frames in pairs; texture-lock check across a deformation).

**From xikhar/papercraft: papercraft (MIT).**
- **What it teaches**: What makes a scene read as cut paper, with numbers from a shipped game.
  - Everything is a flat sheet with thickness: 1.5 to 3% of the hero's height (zero reads as a sticker, thick as foam board). Form comes only from cutting, folding, layering and slotting. Upright round things (trees, posts) are two printed planes slotted at 90 degrees; buildings are folded volumes, never a flat standee; low things are cards facing the camera.
  - Dead matte: diffuse light only, a soft terminator, no specular and no reflection; under about 1% clipped pixels. Any sheen at a grazing angle reads as plastic.
  - One low key from the side: 45 to 65 degrees off the camera axis and 45 to 55 degrees up (20 to 35 at golden hour), with a frontal fill at a quarter to a third of the key. Shadows are soft and coloured, crisp where a card meets the ground.
  - Cards rise on hinges with a springy overshoot and settle. The camera is a long macro lens looking down, with a shallow tilt-shift band of focus.
- **Operations**: `web.capture` (a three.js scene) or `blender.render`.
- **Agent loop**: define the look, write source, judge (clipped pixels under 1%; no specular highlight in a still).
- **Does not transfer**: its code and reference files were not read; its gallery is content, not method.

**From https://www.youtube.com/watch?v=wTu3Xssw67Q (cited; nothing copied).**
- **What it teaches**: Clay with moving fingerprints. SouthernShotty, 554k views.
  - Material: Principled with a warm clay colour and specular 0.5. A fingerprint or smudge image through a Mapping node (the same scale on all axes, about 1.5) as non-colour data drives the roughness, and through a Bump node at strength about 0.5 drives the normal.
  - Lumps: a Displace modifier with a cloud texture at strength about 0.05.
  - The stop-motion boil: key the Mapping node's Z rotation 90 degrees further every 2 frames with constant interpolation, and shift the displacement the same way, so the prints jump as if hands had touched the clay between frames.
  - Animate at 12 frames a second on held keys.
  - Light in that scene: a sun at strength 5 with angle 10 degrees and two warm area lights.
- **Operations**: `blender.render`.
- **Agent loop**: write source, judge (two frames 2 apart differ in surface detail while the outline holds).
- **Does not transfer**: the fingerprint image (find one in our texture library).

## Sources

- https://www.youtube.com/watch?v=nqy-dxAadIY and https://www.youtube.com/watch?v=wTu3Xssw67Q (clay, transcripts read)
- https://www.youtube.com/watch?v=X_nN3eISM_Y (paper cutouts with Geometry Nodes, transcript read)
- https://www.youtube.com/watch?v=noexK8EIwzg and https://www.youtube.com/watch?v=4SjWHBwg7Cw (stepped timing and felt, transcripts read)
- https://www.reddit.com/r/blender/comments/1cikq71/ and https://www.reddit.com/r/blender/comments/1902b1i/
- Cardboard craft: https://www.youtube.com/watch?v=lHaFHPz46kM
- Cardboard craft: https://www.youtube.com/watch?v=O1em_ijMvUk
- Claymation: https://www.youtube.com/watch?v=wTu3Xssw67Q
- Claymation: https://www.youtube.com/watch?v=noexK8EIwzg
- Felt and wool: https://www.youtube.com/watch?v=9NM9oaijmLg
- Felt and wool: https://www.youtube.com/watch?v=9WLixmqMXig
- Layered paper cut: https://www.youtube.com/watch?v=9RMzmZKf7w4
- Layered paper cut: https://www.youtube.com/watch?v=ChqSqDGCTRA
- Mixed-media collage: https://www.youtube.com/watch?v=CMqw9usH8-8
- Mixed-media collage: https://www.youtube.com/watch?v=YZTBRLjBek0
- Pop-up book: https://www.youtube.com/watch?v=geyC6FfMFf8
- Pop-up book: https://www.youtube.com/watch?v=rPqWkTFpY0w
- Grade: https://www.youtube.com/watch?v=u6UVQgzDiek
- Sound: https://www.youtube.com/watch?v=JqTKEpVzykw
- **Practice restated from** https://github.com/arjun988/blender-skills (MIT)
- **Practice restated from** https://github.com/xikhar/papercraft (MIT)
- **Practice restated from** https://www.youtube.com/watch?v=wTu3Xssw67Q (cited; nothing copied)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Paper, collage, clay and stop-motion", "stop motion", "world.render.json"
2. **Fix the look** (write material, step, boil amount, palette, set, camera to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: Difference consecutive frames in `sandbox.run`: with twos, every second difference must be zero inside the subject · search: "stop-motion", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Claymation", "Layered paper cut"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/set.py`, `src/pieces/puppet.py`, `src/pieces/camera.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build set** on its own branch (`src/pieces/set.py`: the set and its layers; rendered alone with the trunk's op and params) · ops `blender.preview`, `material.synth` · world `world_branch`, `world_change` · check: Confirm motion blur is off (`scene.render.use_motion_blur` false) and the output frame rate is 24 · search: "paper set"
6. **Build puppet** on its own branch (`src/pieces/puppet.py`: the character; rendered alone with the trunk's op and params) · ops `blender.preview`, `material.synth` · world `world_branch`, `world_change` · check: Confirm motion blur is off (`scene.render.use_motion_blur` false) and the output frame rate is 24 · search: "paper puppet"
7. **Build camera** on its own branch (`src/pieces/camera.py`: camera, light and the stepped frame rate; rendered alone with the trunk's op and params) · ops `blender.preview`, `material.synth` · world `world_branch`, `world_change` · check: Confirm motion blur is off (`scene.render.use_motion_blur` false) and the output frame rate is 24 · search: "paper camera"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render` · world `world_change` · check: every item under Checks, legible text included · search: "Paper, collage, clay and stop-motion grade", "Paper, collage, clay and stop-motion sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`set` builds `src/pieces/set.py`; `puppet` builds `src/pieces/puppet.py`; `camera` builds `src/pieces/camera.py` · merge order: set, then puppet, then camera; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: frame step (on twos) and material are trunk's `src/look.md`; the `.blend` is rebuilt (`recompute`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Claymation sub-look's values into `src/look.md`, take-b the Layered paper cut values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
