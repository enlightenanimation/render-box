---
name: hand-painted-3d
title: Hand-painted 3D
description: A real 3D scene whose surfaces look painted by hand, with brush marks that belong to the objects and stay on them when the camera or a character moves.
aliases: hand painted 3d, painterly 3d, brush stroke 3d, painted textures, arcane style, spider-verse style, oil paint 3d, watercolour 3d, stroke geometry, painted game textures, 手绘三维, 绘画风三维, painterly textures, brushed textures, hand-painted look, painted models, storybook 3d
not: Paint made in picture space, a filter over the frame or a matte background, belongs to Painted, watercolour and matte; clean simplified surfaces belong to Stylized 3D.
---

# Hand-painted 3D

A real 3D scene whose surfaces look painted by hand, with brush marks that belong to the objects and stay on them when the camera or a character moves. It differs from "Painted, watercolour and matte" because the paint lives in the scene, not in a flat picture or a filter over the frame.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Comic-print 3D.** Halftone dots in shadows, hatching lines, misregistered colour offset of 2 to 4 px, animation on 2s, ink lines on edges; reads as print, not paint. Also called Spider-Verse style, halftone 3D, comic book render. Differs by: Animation on 2s: hold each pose two frames while the camera moves on 1s; Halftone dots only in shadow and mid tones, dot pitch about 1/120 of frame height; Red and cyan offset of 2 to 4 px on out-of-focus areas instead of blur; Ink lines by Freestyle, `line_thickness` 1.5 to 2.5 px, plus drawn hatch textures. Route: Today: `blender.render` (passes) > `glsl.render` or `sandbox.run` (dots, offset) > `media.transcode`; Cycles (today, and on CPU machines): render passes, then dots and offsets in `glsl.render` or `sandbox.run`. EEVEE (GPU machines, being built): Shader to RGB ramps drive dot masks in the material itself. Tell it apart by: Consecutive character frames are identical in pairs; Dot pattern present below 0.5 luma and absent above 0.8; Channel offset measured only outside the focal subject.
- **Hand-painted game texture.** All light painted into the base-colour texture; render unlit (emission) or with one soft light; texel density constant; no normal or roughness maps. Also called WoW style, diffuse-only, hand-painted low poly. Differs by: Base-colour map only; emission shader or one soft light at strength 1 with world at 1; Texel density constant, about 512 px per metre; Painted gradient from dark at the bottom to light at the top of each prop; Edge highlights painted 2 to 4 texels wide. Route: Today: import > `material.synth` or painted maps > `blender.check` > `blender.render` > `image.sheet`; Cycles (today, and on CPU machines): emission material; samples 16 are enough. EEVEE (GPU machines, being built): the same emission material renders in a fraction of the time. Tell it apart by: Render under two different light rigs differs by under 2 % of pixels: the light is in the texture; No normal or roughness map in the export; Texture sheet shown in the delivery.
- **Oil paint filter still.** Screen-space Kuwahara filter size 8 to 14 at 2K over a normally lit render; stills only, because the filter swims in motion. Also called Kuwahara look, oil painting render. Differs by: Kuwahara node Type Anisotropic, Size 8 to 14 at 2K (scale by height / 1080), Sharpness 0.5 to 0.75; Stills only; Posterize Steps 6 to 8 mixed at 50 % before the filter; Canvas texture overlay at 10 to 20 %. Route: Today: `blender.render` (compositor Kuwahara) or `sandbox.run` filter > `image.edit`; The filter is a compositor node and runs the same after either engine. Tell it apart by: Edge sharpness preserved: object boundaries stay within 2 px of the unfiltered render; Fine texture energy drops by at least half inside surfaces; One frame only in the delivery.
- **Painterly animation.** Faceted or brush-map normals mixed at about 0.15 to 0.5, object-space mapping, 3 to 5 value steps, Standard view transform; strokes stay on the surface in motion. Also called Arcane look, painterly render, brushy 3D. Differs by: Brush normal map as non-colour data on Object coordinates, mixed with faceted normals at 0.15 to 0.5; Normal Map strength about 5; Value steps 3 to 5 per material; view transform "Standard"; Stroke noise held for 2 or 3 frames, never per frame; Roughness 1, specular 0, so no highlights break the paint. Route: Today: `blender.preview` > `blender.render` > `sandbox.run` (grade); Cycles (today, and on CPU machines): steps from normal dot a fixed light vector through a constant Color Ramp into emission. EEVEE (GPU machines, being built): Diffuse BSDF > `ShaderNodeShaderToRGB` > Color Ramp, with real lights. Tell it apart by: Strokes stay fixed to the surface: tracked points move with the mesh, not the screen; 3 to 5 luma peaks per material; No specular highlight above 0.9 luma.
- **Stroke geometry.** Visible stroke shapes are real geometry scattered on surfaces, each with a brush alpha; stroke density and length are set per object, and normals are borrowed from a smooth proxy. Also called brushstroke meshes, painted leaf cards. Differs by: Stroke cards 2 to 6 % of object size, aligned to a flow direction; Card normals copied from a smooth proxy so the mass shades as one form; Brush alpha with 3 or 4 variants chosen by a seeded random value; Density lower in shadow, higher at the focal point. Route: Today: `blender.render` (Geometry Nodes scatter, or the extension) > `sandbox.run` (grade); Cycles (today, and on CPU machines): alpha cards with transparent bounces raised to 16 or more. EEVEE (GPU machines, being built): material `surface_render_method` 'DITHERED' with `taa_render_samples` 64. Tell it apart by: Individual stroke shapes visible at the silhouette; Strokes move with the surface in a turn; No card seen edge-on as a line.
- **Stylised PBR with painted detail.** Full PBR lighting with simplified painted maps: large shapes, soft gradients, roughness 0.5 to 0.8, exaggerated edge wear painted in; nearer Stylized 3D than paint. Also called stylized materials, hand-painted PBR. Differs by: Roughness 0.5 to 0.8 with large painted variation, no micro detail; View transform "Khronos PBR Neutral"; Bevels wide and soft so edge highlights read as painted; Saturation 1.05 to 1.15. Route: Today: `material.synth` > `blender.preview` > `blender.render`; Cycles (today, and on CPU machines): the default route of the column. EEVEE (GPU machines, being built): ray tracing on (`use_raytracing`) for soft reflections. Tell it apart by: Responds to light: two light rigs change over 20 % of pixels (unlike painted-light textures); No texture detail finer than 4 px at 1080p; Palette adherence at least 85 %.
- **Watercolour 3D with line.** Pale washes with paper white left, pigment darker at shape edges, a thin uneven line; saturation under 0.6 and a paper multiply at 20 to 30 %. Also called watercolor shader, ink and wash 3D. Differs by: Saturation under 0.6, paper white kept on 10 to 25 % of the frame; Edge darkening: multiply a blurred inverted edge mask at 15 to 25 %; Freestyle `thickness` 1 to 2 px with 30 % variation, line colour dark brown, not black; Paper texture multiplied at 20 to 30 %. Route: Today: `blender.render` (flat passes, Freestyle) > `sandbox.run` (wash, paper) > `media.transcode`; Cycles (today, and on CPU machines): flat emission passes plus Freestyle, wash built in `sandbox.run`. EEVEE (GPU machines, being built): Shader to RGB ramps give the flat washes directly. Tell it apart by: Paper white share 10 to 25 %; Mean saturation under 0.6; Line luma above 0.1: no pure black.

## What makes it read

1. Strokes are attached to surfaces. A stroke on a sleeve moves with the sleeve; between two frames no stroke slides across the object. Measure: optical flow of the stroke texture equals the flow of the surface under it.
2. Stroke size is set per object, relative to the frame: large on background masses (3 to 6 % of frame height), small on the focal subject (0.5 to 1.5 %).
3. Three to five value steps per material, not a smooth gradient. A histogram of a lit object shows clear clusters.
4. Shadows are a hue, not grey: shade is the base colour shifted 20 to 40 degrees toward blue or violet and 30 to 50 % darker.
5. Edges are broken: the silhouette has stroke-end irregularity of 1 to 3 px at 1080p, except on built, hard objects.
6. Nothing photographic: no depth-of-field blur wider than a stroke, no lens flare, no noise-free mirror reflections.
7. One palette for the whole scene: 12 to 24 mixed colours, one saturated accent.
8. Poses are loose. A stiff, symmetrical pose exposes the 3D underneath faster than any shader fault.

## Define the look first

- Palette: default 16 colours taken from one reference painting; write them as hex in `look/palette.json`.
- Stroke: default flat-brush dabs, length to width 3:1, following the form (around cylinders, along limbs).
- Light: default one warm key sun and one cool shadowless fill aimed at the shade; world colour very dark blue.
- Camera: default slow moves only; long lens (50 to 85 mm) flattens forms like a painting.
- Motion: default animation on twos; stroke noise held for two frames.
- Texture: default canvas or paper tooth at 5 to 8 % strength, fixed to the screen.
- Which sub-look: default painted normals for moving characters, stroke layers for environments.

## Build it

### Cycles route

`blender.render` draws with Cycles today (EEVEE for GPU machines is being built), so every step below works without EEVEE.
1. Set the view transform to Standard (`scene.view_settings.view_transform = "Standard"`), look None. AgX and Filmic grey the chosen colours.
2. Light rig: sun 1 (key) colour about #FFC58A, strength 4 to 6; sun 2 (fill) colour about #7FA6FF, strength 0.5 to 1, `cycles.cast_shadow = False`, aimed into the shadow side; world colour about #05070F.
3. Painted normals route: give each object a UV map; build a normal texture from brush marks (a Voronoi texture with Manhattan distance, its coordinates warped by a noise of scale 2 and strength 0.1 to 0.2, cell colour used as a random normal offset of 15 to 35 degrees); feed it to the Principled BSDF normal through a Normal Map node set to object space; roughness 1, specular 0. Values from a tutorial: brush-stroke normal map as non-colour data on Object coordinates, mixed into the facet pattern at about 0.15, Normal Map strength about 5, blended with the facets at 0.3 to 0.5, and the matching brush colour texture overlaid on base colour with the same mapping. The shading breaks into facets that hold still on the surface.
4. Value steps: Shader to RGB is EEVEE-only and EEVEE is being built for GPU machines. In Cycles, per object: take the dot product of the painted normal and a fixed light vector inside the material, pass it through a Color Ramp set to Constant with 3 to 5 stops of palette colours, and use it as base colour or emission (exact palette colours per object). Whole-frame alternative: hard lights (sun angle 0.5 degrees) and a compositor Posterize at 5 to 7 steps mixed at 50 %.
5. Cell-noise paint route: Voronoi (Manhattan) into a Color Ramp of three or four related colours from the palette, as base colour; warp input with low-frequency noise.
6. Unlit texture route: bake or paint light into the colour map and use an Emission shader at strength 1.
7. Compositor pass on the render: Kuwahara node (anisotropic, size 4 to 8 at 1080p; scale the size with resolution), then a paper texture mixed with Overlay at 0.06.
8. Outline, if wanted: Freestyle (works with Cycles) with thickness 1.5 to 2.5 px and a small thickness-noise modifier, or the Grease Pencil Line Art modifier.
9. Preview with `blender.preview` at 8 to 16 samples; final at 64 to 128 samples with denoise on. Flat materials converge fast.

### EEVEE route (GPU machines, being built)

Ruling of 13 Dec: EEVEE is being added to `blender.render` on GPU machines; the Cycles route above stays the default and the only one on CPU machines. Names below are present in Blender's source mirror (RNA definitions); the Python reference pages were blocked.
- Engine: `scene.render.engine = 'BLENDER_EEVEE'` (the rewritten EEVEE; the `_NEXT` name is gone from the source).
- Value steps: Shader to RGB works here and only here. Diffuse BSDF > Shader to RGB > Color Ramp (Constant, 3 to 5 stops) > Emission. In Cycles keep the normal-dot-light ramp.
- Samples: `scene.eevee.taa_render_samples` 64. Ray tracing off for flat painted looks (`scene.eevee.use_raytracing = False`); on only when reflections matter.
- Shadows live on the light: `light.use_shadow`, `light.use_shadow_jitter` with `light.shadow_jitter_overblur` for soft edges. Hard-edged toon shadows: jitter off, small light radius.
- No Bloom setting exists: add glow with a compositor Glare node.
- Transparent stroke cards: material `surface_render_method` 'DITHERED' (default) or 'BLENDED'; blended cards sort per object, so prefer dithered with more samples.
- Freestyle lines render with either engine; the Kuwahara filter is a compositor node and does not depend on the engine.
- Light Path tricks (camera-ray switches) are Cycles only.

### In a page or shader

- Three.js in a HyperFrames page: `MeshToonMaterial` with a three-step gradient map, a normal map made of brush facets, and a full-screen Kuwahara fragment pass (radius 4 to 6 px). Capture with `web.capture`.
- `glsl.render` for signed-distance scenes: quantise `dot(n, l)` into three bands and perturb `n` with a cell noise evaluated in object space, never in screen space.

### On footage

Not the home of this style. To make footage look hand-painted, see the Painted, watercolour and matte style. `video.depth` plus a re-lit painted proxy is possible but nobody rendered it here.

### Notes that hold on every route

- Compositor Kuwahara, Posterize and Glare take their settings as input sockets in current Blender (Kuwahara: Size, Type, Uniformity, Sharpness, Eccentricity, High Precision; Posterize: Steps). Set `node.inputs["Size"].default_value`. View transform strings confirmed: "Standard", "Khronos PBR Neutral", "AgX".

### Grade and finish

- **View transform:** Standard, so painted colours are exact.
- **Contrast:** Three to five value steps per material; hard light; compositor Posterize at 5 to 7 steps mixed at 50 % if steps are missing.
- **Palette and saturation:** 12 to 24 mixed colours, one accent. Shadows are the base hue shifted 20 to 40 degrees toward blue or violet, not darker grey.
- **Texture and order:** Kuwahara (anisotropic, size 4 to 8 at 1080p) then canvas or paper overlay at 5 to 8 %, fixed to the screen and held two frames. No photographic bloom, blur or lens grain.
- **Measure:** Palette adherence at least 90 % within Delta E 6; 3 to 5 luma peaks on the focal object; stroke stability residual under 2 %.
- **Apply with:** `blender.render` (Standard, Kuwahara, Posterize, Mix overlay), `sandbox.run` (palette LUT).

### Sound

- **Palette:** Warm, acoustic and a little imperfect, like the brushwork: solo cello or viola, nylon guitar, wooden flute, harp, hand percussion. Ambience is natural (wind in grass, water, birds). Effects are soft and organic: cloth, wood, footsteps on earth.
- **Tempo and rhythm:** 60 to 90 bpm, rubato allowed; phrases breathe with the camera.
- **Mix and effects:** Close-miked and intimate with a small warm room; roll highs off gently above 10 kHz. Slight timing looseness in the MIDI (shift notes by up to 15 ms) keeps it human. -16 LUFS, wide dynamics, no hard limiting.
- **Made with:** `music.midi` + `music.render` (VCSL strings and plucked instruments), `sound.cues`, `foley.events`, `mix.build` with a short room. Library: VCSL, ambience.

### Operations and skills used today

`blender.render`, `blender.preview`, `blender.check`, `material.synth` (tileable stroke maps), `web.capture`, `glsl.render`, `sandbox.run` for the checks, library textures (paper, canvas).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One low rock with brush strokes in its colour and no specular highlight, one still.",
  "style": "Hand-painted 3D",
  "checks": [
    "three tones are visible on the rock, with hard edges between them",
    "no specular highlight anywhere",
    "the silhouette reads at 160 px"
  ],
  "op": "blender.preview",
  "params": {
    "script": "src/scene.py",
    "frame_start": 1,
    "frame_end": 1,
    "samples": 16
  },
  "sources": [
    "src/look.md",
    "src/scene.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/scene.py`: clears the startup scene, then adds a low-polygon rock with shade flat off, a material whose colour is a noise through a colour ramp with constant steps (three painted tones) and roughness 1, a warm key and a cool sky fill, and a 50 mm camera.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** count tone clusters on the rock with `sandbox.run`; `measure.visual` against the reference board.

## Motion

24 fps output. Characters on twos, fast actions on ones. Hold stroke noise seeds for two frames so texture and pose change together. Camera moves are slow and eased; cuts replace fast moves. Avoid cloth or limb deformation with large stretched UVs: strokes stretch with them.

## Production

This style follows the `animated-3d-film` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `bible`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Keep the preview render simple (a few lights and sky) and compare screenshots while painting; render with `blender.render` or `model.preview`. | `blender.render`, `model.preview`, `measure.layout`, `sandbox.run` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `assets` | Break down reference and plan which details are modelled and which are painted. | `model.preview` | `model.preview`: `model.preview` turntable shows no seams |
| `layout` | Camera: default slow moves only; long lens (50 to 85 mm) flattens forms like a painting. | as the base stage | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `animation` | Motion: default animation on twos; stroke noise held for two frames. | `measure.visual`, `sandbox.run` | `measure.visual`: Stroke stability: render two consecutive frames of a moving object, warp frame 1 to frame 2 by the object's ... |
| `lighting` | Light: default one warm key sun and one cool shadowless fill aimed at the shade; world colour very dark blue. | `blender.render` | `measure.grade`: Palette adherence at least 90 % within Delta E 6; 3 to 5 luma peaks on the focal object; stroke stability ... |
| `compositing` | First and last frames from the First render world on `blender.preview`, judged before the whole piece is made. | `blender.preview`, `blender.render` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `edit` | Camera moves are slow and eased; cuts replace fast moves. | as the base stage | `measure.cuts`: hard cuts land on the planned cut times |
| `sound` | Tempo and rhythm: 60 to 90 bpm, rubato allowed; phrases breathe with the camera. | `music.midi`, `music.render`, `sound.cues`, `foley.events` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: Standard, so painted colours are exact. | `measure.visual`, `blender.check`, `blender.render`, `sandbox.run` | `measure.visual`: unlit render matches the painted map within tolerance (`measure.visual`) |

## Loop

**Look brief.** Hand-painted 3D adds these lines to `src/look.md`, each with a value: palette, stroke, light, camera, motion, texture, which sub-look. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes hand-painted 3d look right"}`; `docs_list {q: "what goes wrong with hand-painted 3d"}`; `docs_list {q: "how do I check hand-painted 3d is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Stroke stability: render two consecutive frames of a moving object, warp frame 1 to frame 2 by the object's motion vector, and compare; residual should be under 2 % mean absolute difference (`measure.visual` on the ...; Value steps: luma histogram of the focal object has 3 to 5 peaks; Palette: at least 90 % of pixels within Delta E 6 of a palette colour (script with `colour` in `sandbox.run`). Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: stroke stability: render two consecutive frames of a moving object, warp frame 1 to frame 2 by the object's motion vector, and compare; residual should be under 2 % mean absolute difference (`measure.visual` on the ... · 2 the full palette, line and light on that still, check: value steps: luma histogram of the focal object has 3 to 5 peaks · 3 motion at the look's own cadence (lookup), check: palette: at least 90 % of pixels within Delta E 6 of a palette colour (script with `colour` in `sandbox.run`) · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: word faces in one flat paint colour, brush texture kept off their strokes.
- Stroke stability: render two consecutive frames of a moving object, warp frame 1 to frame 2 by the object's motion vector, and compare; residual should be under 2 % mean absolute difference (`measure.visual` on the pair, or a `sandbox.run` script).
- Value steps: luma histogram of the focal object has 3 to 5 peaks.
- Palette: at least 90 % of pixels within Delta E 6 of a palette colour (script with `colour` in `sandbox.run`).
- Common failures: (1) strokes swim because the texture is in screen space: move it to UV or object space; (2) stroke size changes between shots: tie size to output height, not pixels; (3) it looks like plastic with a filter: remove specular, harden the light, reduce to the palette.
- `measure.text_match` does not read text: it scores how well a picture matches a described subject, and it fails frames that are mostly words unless `allow_text` is set. To check a title, use `measure.layout` on the page's SVG or trace (`expect` lists the strings; contrast and size are checked), or read pixels with tesseract in `sandbox.run`.
- `measure.visual` compares a candidate with a reference (SSIM, PSNR, Delta E, changed pixels). It has no palette or area-share reading: count palette adherence and shares with numpy in `sandbox.run`.

## Not available yet

- Brushstroke Tools (Blender Studio extension): fill and draw stroke layers bound to a surface with an editable flow.
- Blender compositor finishing nodes (Kuwahara, Posterize) as a named recipe in the Blender skill.
- lutgen-rs: a palette LUT so every frame lands on the chosen colours.
- painterPython (curved-stroke painter): paints texture maps from a flat colour bake.
- Mat-Baker and nodebpy or Geometry Script: bake a painted material to maps, and write the painted-normal node tree once as a function.
- For the Comic-print 3D sub-look: To add: didder.
- For the Hand-painted game texture sub-look: To add: Ucupaint, Mat-Baker.
- For the Oil paint filter still sub-look: To add: PainterPython (Hertzmann curved strokes).
- For the Painterly animation sub-look: To add: Brushstroke Tools.
- For the Stroke geometry sub-look: To add: Brushstroke Tools.
- For the Stylised PBR with painted detail sub-look: To add: Mat-Baker.
- For the Watercolour 3D with line sub-look: To add: p5.brush, G'MIC.
- For the grade: lutgen-rs; Brushstroke Tools; colour-science.

Not verified for this page:

- Brushstroke Tools and Grease Pencil strokes rendering correctly under Cycles in `blender.render`; the tutorials use EEVEE.
- Shader to RGB steps are EEVEE-only; the Cycles replacement in step 4 is my substitution.
- Kuwahara node sizes come from tutorials at 1080p. Nothing here was rendered.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: values come from tutorials for other tools; nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From https://www.youtube.com/watch?v=s8N00rjil_4 (cited; nothing copied).**
- **What it teaches**: Painterly 3D by painting over an object-space normal map. Cody Gindy, 1.78M views.
  - Bake an object-space normal map of the unwrapped model. Cover it with brush strokes, each stroke taking the colour of the spot under it. Each stroke is then one flat normal, so light falls on the model in strokes.
  - Plug it back in as non-colour data through a Normal Map node set to object space.
  - Reading the map: a gradual colour change is a curved surface, a solid stretch is a flat facet. A solid stroke over a bevel shades flat while the outline stays round.
  - Why it holds up: strokes react when lights move or change colour; the camera can move; it works on glossy and metallic materials; the node tree stays small. A base colour painted with jittered strokes adds variation.
  - Ours: no hand painting, so stamp the strokes in code: place brush-shaped patches over the baked map and fill each with the normal sampled at its centre.
- **Operations**: `blender.render` (bake, then render), `sandbox.run` (the stamping).
- **Agent loop**: write source, render, judge (move the light: stroke shapes stay, their brightness changes).
- **Does not transfer**: the paint programs it uses.
- **Unverified**: the Normal Map node exists (`ShaderNodeNormalMap`); its object-space setting was not found by name in the fetched source.

## Sources

- https://www.youtube.com/watch?v=s8N00rjil_4 (painted object-space normals)
- https://www.youtube.com/watch?v=fKd-ViC1ZjA (Brushstroke Tools layers)
- https://www.youtube.com/watch?v=5B6nfYUhIVQ (paint filter parameters)
- https://www.youtube.com/watch?v=tbWBIT28Zts (Standard view, two-sun rig)
- https://www.youtube.com/watch?v=mNlL77U0IL8
- https://extensions.blender.org/add-ons/brushstroke-tools/ , https://studio.blender.org/blog/project-gold-premiere/
- https://www.reddit.com/r/blender/comments/1rilg3w/tried_to_render_with_stylized_painterly_textures/ (what viewers criticise)
- Comic-print 3D: https://www.youtube.com/watch?v=c2H8VdyiXLY
- Comic-print 3D: https://www.youtube.com/watch?v=XfcOLjF7EY8
- Hand-painted game texture: https://www.youtube.com/watch?v=5nwoGU_ZmhY
- Hand-painted game texture: https://www.youtube.com/watch?v=cT5PJKMPTdg
- Oil paint filter still: https://www.youtube.com/watch?v=46fuMAR-vlA
- Oil paint filter still: https://www.youtube.com/watch?v=s8N00rjil_4
- Painterly animation: https://www.youtube.com/watch?v=s8N00rjil_4
- Painterly animation: https://www.youtube.com/watch?v=UfSw6428bcc
- Stroke geometry: https://www.reddit.com/r/blender/
- Stroke geometry: https://www.youtube.com/watch?v=46fuMAR-vlA
- Stylised PBR with painted detail: https://www.youtube.com/watch?v=mNlL77U0IL8
- Stylised PBR with painted detail: https://www.youtube.com/watch?v=5nwoGU_ZmhY
- Watercolour 3D with line: https://www.youtube.com/watch?v=_qZ51VLE3AA
- Watercolour 3D with line: https://www.youtube.com/watch?v=f8CaaIK2f_E
- Grade: https://www.youtube.com/watch?v=s8N00rjil_4
- Grade: https://www.youtube.com/watch?v=5B6nfYUhIVQ
- Grade: https://www.youtube.com/watch?v=tbWBIT28Zts
- Grade: https://www.youtube.com/watch?v=PNtMAxYaGyg
- Sound: https://en.wikipedia.org/wiki/Arcane_(TV_series
- **Practice restated from** https://www.youtube.com/watch?v=s8N00rjil_4 (cited; nothing copied)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Hand-painted 3D", "hand painted 3d", "world.render.json"
2. **Fix the look** (write palette, stroke, light, camera, motion, texture, which sub-look to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: Stroke stability: render two consecutive frames of a moving object, warp frame 1 to frame 2 by the object's motion vector, and compare; residual should be under 2 % mean absolute difference (`measure.visual` on the pair, or a `sandbox.run` script) · search: "painterly 3d", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Hand-painted game texture", "Watercolour 3D with line"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/model.py`, `src/pieces/paint.py`, `src/pieces/set.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build model** on its own branch (`src/pieces/model.py`: the model; rendered alone with the trunk's op and params) · ops `blender.preview`, `material.synth` · world `world_branch`, `world_change` · check: Value steps: luma histogram of the focal object has 3 to 5 peaks · search: "hand-painted 3d model"
6. **Build paint** on its own branch (`src/pieces/paint.py`: the painted material; rendered alone with the trunk's op and params) · ops `blender.preview`, `material.synth` · world `world_branch`, `world_change` · check: Value steps: luma histogram of the focal object has 3 to 5 peaks · search: "hand-painted 3d paint"
7. **Build set** on its own branch (`src/pieces/set.py`: set, light and camera; rendered alone with the trunk's op and params) · ops `blender.preview`, `material.synth` · world `world_branch`, `world_change` · check: Value steps: luma histogram of the focal object has 3 to 5 peaks · search: "hand-painted 3d set"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render`, `blender.check` · world `world_change` · check: every item under Checks, legible text included · search: "Hand-painted 3D grade", "Hand-painted 3D sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`model` builds `src/pieces/model.py`; `paint` builds `src/pieces/paint.py`; `set` builds `src/pieces/set.py` · merge order: set, then model, then paint; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: brush scale and palette are trunk's `src/look.md`; painted textures are images and never merge: `take_ours` or `take_theirs` by the render. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Hand-painted game texture sub-look's values into `src/look.md`, take-b the Watercolour 3D with line values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
