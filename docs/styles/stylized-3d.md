---
name: stylized-3d
title: Stylized 3D
description: 3D that keeps real light and volume but simplifies shape, colour and surface on purpose, as animated features and friendly games do.
aliases: stylised 3d, pixar style, animated feature look, cartoon 3d, soft 3d, clay render look, cute 3d, toy-like 3d, stylized render, appealing 3d characters, vinyl toy look, 风格化三维, 卡通三维, rounded shapes, soft rounded characters, family animated film, toy-like characters, cartoony 3d
not: Flat bands with outlines belong to Toon and cel; visible brush marks on surfaces belong to Hand-painted 3D; flat facets belong to Low poly, voxel and PS1 retro.
---

# Stylized 3D

3D that keeps real light and volume but simplifies shape, colour and surface on purpose, as animated features and friendly games do. The viewer should read designed shapes first and rendering second.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **2D and 3D mixed illustration.** Drawn strokes placed in 3D space over simple shaded forms, flat colours, line weight 2 to 4 px, camera moves revealing parallax. Also called grease pencil 3d, 2. Differs by: Drawn strokes on planes or as Grease Pencil objects placed in depth; Simple shaded forms beneath, flat colours; Line weight 2 to 4 px at delivery size; Slow camera move to show parallax. Route: Cycles (works today): `blender.render` (Grease Pencil renders in Cycles as geometry); EEVEE (GPU machines, being built): the usual engine for Grease Pencil work. Tell it apart by: Lines keep constant screen weight within 1 px; Parallax visible between at least three depth layers; No realistic shading gradients.
- **Cozy room and soft pastel.** Bevels 5 to 10 % of object size, roughness 0.5 to 0.7, pastel palette of 4 to 6 hues, one large soft light, orthographic or 80 mm lens. Also called cozy room, smooth 3d, soft 3d illustration. Differs by: Bevels 5 to 10 % of object size, 3 or more segments; Roughness 0.5 to 0.7 everywhere; no textures or only large soft ones; Palette 4 to 6 pastel hues; One large soft light plus sky; orthographic or 80 mm camera. Route: Cycles (works today): `blender.render` at 128 samples; EEVEE (GPU machines, being built): a common choice: jittered soft shadows and 32 samples. Tell it apart by: No hard specular highlights; Edges read as rounded at delivery size; Hue count at or under 6.
- **Feature-animation character look.** Large eyes and simplified forms, Subsurface Weight 0.15 to 0.3 on skin, soft key plus strong warm rim, 50 to 85 mm, saturated but few hues. Also called pixar style, stylized character, appeal. Differs by: Proportions simplified: large eyes, small nose, clean silhouettes; Skin: Subsurface Weight 0.15 to 0.3, roughness 0.45; Key soft and warm, rim strong at 2 to 3 times key, fill cool; Lens 50 to 85 mm; few hues, saturated. Route: Cycles (works today): `blender.render` at 256 samples; EEVEE (GPU machines, being built): good for turnarounds; subsurface is softer than Cycles. Tell it apart by: Rim light separates the full silhouette from the background; Eyes carry one clear highlight each; No noisy texture detail on skin or cloth.
- **Ghibli-style foliage and backgrounds.** Leaf cards with normals transferred from a blob, two or three flat greens by constant ramp, painted sky; no realistic bark or leaf texture. Also called ghibli trees, anime nature 3d, fluffy trees. Differs by: Leaf cards on a blob; Data Transfer modifier copies the blob normals (`data_types_loops = {"CUSTOM_NORMAL"}`); Two or three flat greens from a constant ramp on normal dot light; Leaf alpha from a brush-shaped texture; Painted or gradient sky; no realistic bark. Route: Cycles (works today): `blender.render` with the constant-ramp material (Shader to RGB is not available in Cycles); EEVEE (GPU machines, being built): the tutorial route as written: Diffuse into Shader to RGB into a ramp, `surface_render_method` DITHERED for leaf alpha. Tell it apart by: A crown shades as one mass with two or three tones; Leaf edges look brushed, not geometric; No specular highlights on foliage.
- **Painterly 3D.** Brush strokes in textures and on silhouettes, Kuwahara compositor pass size 4 to 8, stepped animation on twos, painted highlights instead of specular. Also called arcane style, brushstroke 3d, painted 3d. Differs by: Brush strokes painted into base colour and roughness; Compositor Kuwahara node, size 4 to 8, anisotropic; Animation stepped on twos; Highlights painted, specular kept low (Specular IOR Level 0.2). Route: Cycles (works today): `blender.render` then the Kuwahara node in the compositor; EEVEE (GPU machines, being built): works with the same compositor pass. Tell it apart by: Stroke shapes visible at 100 % on flat areas; Edges of forms are broken by strokes, not clean; Motion holds for two frames.
- **Vinyl toy and plastic figure.** Glossy plastic (roughness 0.15 to 0.3, Coat Weight 0.5), seam lines, chunky proportions about 2.5 heads tall, studio sweep with soft shadow. Also called art toy, designer toy, blind box figure. Differs by: Plastic: roughness 0.15 to 0.3, Coat Weight 0.5; Proportions about 2.5 heads tall, thick limbs; Seam lines as shallow grooves 0.3 mm; Studio sweep with one soft shadow. Route: Cycles (works today): `blender.render` at 256 samples; EEVEE (GPU machines, being built): fine with ray tracing on. Tell it apart by: Highlights are soft and broad on every part; Colours are flat per part with no texture noise; Figure stands on a visible contact shadow.

## What makes it read

1. Proportions are pushed: heads, hands, roofs and props 1.2 to 2 times real size; thin parts thickened.
2. Silhouettes are simple. Each object reads as two or three primary shapes at thumbnail size.
3. Edges are soft and large: bevels of 2 to 10 percent of object size, not millimetres.
4. A planned palette of 4 to 6 hues with one accent; saturation higher than a photograph, values grouped into light, mid and dark.
5. Roughness is high and simple (0.5 to 0.9). Little or no micro-detail, no photo textures with baked shadows.
6. Light is soft and coloured: warm key, cool fill, a visible rim.
7. Detail is clustered: busy areas beside rest areas, never even noise everywhere.

## Define the look first

- Shape language: round, square or triangular. Default: round.
- Palette: list hex values for 4 to 6 hues and the accent. Default: warm analogous with a cool accent.
- Surface: clean gradient, brush-stroke, or cell-painted. Default: clean gradient.
- Light: key direction and colour, fill colour, rim yes or no. Default: warm key at 45 degrees, sky-blue fill, rim on.
- Camera: focal length 35 to 85 mm, slight high angle. Default: 50 mm.
- Motion: smooth on ones, or stepped on twos for a handmade feel. Default: ones with strong ease.

## Build it

### Cycles route

Cycles is the only engine offered. Everything below uses the Principled BSDF or emission, so it renders today.
1. Model chunky: start from primitives, Subdivision Surface at 2 levels, Bevel modifier with a large width. For generators, build Geometry Nodes trees by script.
2. Base material: Principled BSDF, roughness 0.6 to 0.8, Specular IOR Level 0.2 to 0.3, Subsurface Weight 0.05 to 0.15 for a soft clay-like roll-off. Colour from a Color Ramp over a gradient (object Z or a noise) rather than one flat value.
3. Painterly surface: replace the true normal with faceted normals. Mix the Geometry normal with a Voronoi-driven vector, add a Noise Texture on Object coordinates at factor about 0.15. Add a brush-stroke normal map (Non-Color, Object coordinates): mix it into the facets at 0.15, pass it through a Normal Map node at strength up to 5, and blend with the facets at 0.3 to 0.5. Overlay the matching brush colour texture on the base colour.
4. Hand-painted colour: a Voronoi Texture with Manhattan distance, its input vector warped by a low-frequency Noise Texture, through a Color Ramp of three or four related colours into base colour.
5. Foliage: a smoothed blob as emitter; instance leaf cards on it (Geometry Nodes Distribute Points on Faces plus Instance on Points, random scale). Add a Data Transfer modifier copying Face Corner custom normals from the smooth blob so the crown shades as one mass. Give leaves two or three tones from a Color Ramp set to Constant, driven by the dot product of the transferred normal and a fixed light vector, into the Principled base colour or an Emission shader.
6. Light: a sun at strength 2 to 4 with angle 10 to 20 degrees, a Sky or flat-colour world at 0.5 to 1.0 in the fill colour, one rim sun from behind at 3 to 5.
7. Colour management: Standard or AgX with a punchy look; raise saturation in the compositor by 1.1 to 1.2.
8. Preview with `blender.preview` at 16 samples, render with `blender.render` at 64 to 128 with denoise.

### EEVEE route (GPU machines, being built)

Use it for Shader to RGB foliage and painterly tutorials followed as written, and for fast turnarounds. Soft look: `use_raytracing = True`, `ray_tracing_method = "SCREEN"`, `fast_gi_method` left at default, light `shadow_soft_size` 0.3 to 1.0 with `use_shadow_jitter = True` for soft shadows. Subsurface and Coat sockets keep their names. Transferred custom normals work the same in both engines. Set `scene.render.engine = "BLENDER_EEVEE"` (the only EEVEE name in 5.3; `BLENDER_EEVEE_NEXT` is gone). Quality is `scene.eevee.taa_render_samples` (16 to 64). There is no Bloom setting (`use_bloom` does not exist): use the compositor Glare node with Type set to Bloom. Ambient occlusion and screen-space reflection switches are gone too; `scene.eevee.use_raytracing` with `ray_tracing_method` `SCREEN` or `PROBE` replaces them. Shadows are per light (`light.use_shadow`, `use_shadow_jitter`, `shadow_jitter_overblur`) and per object (`visible_shadow`), with `scene.eevee.use_shadows`, `shadow_ray_count` and `shadow_step_count` for the scene. Materials choose `surface_render_method` `DITHERED` or `BLENDED`, and `use_backface_culling`. The Cycles route above stays the one that works today and on CPU machines. Names confirmed in `rna_scene.cc`, `rna_material.cc` and `rna_light.cc` of the 5.3 release source; not rendered.

### In a page or shader

`web.capture` with three.js: MeshToonMaterial or MeshStandardMaterial with a gradient map, soft shadows, a hemisphere light. Good for isometric scenes and product-like toys that must run live.

### On footage

Not a footage look. Use the Footage with VFX style when 3D is set into a plate.

### Notes that hold on every route

- Socket names on the Principled BSDF in 5.3 are "Subsurface Weight", "Specular IOR Level", "Coat Weight", "Sheen Weight" and "Transmission Weight".
- The Data Transfer modifier takes `data_types_loops = {"CUSTOM_NORMAL"}`.

### Grade and finish

- **View transform:** Khronos PBR Neutral when saturated chosen colours must survive real lighting; Standard for fully flat looks; AgX greys them.
- **Contrast:** Medium. Three clear value groups (background, subject, accent). Blacks 0.04 to 0.08: stylised pictures rarely go to full black.
- **Palette and saturation:** Designed palette of 5 to 8 hues; mean saturation 0.45 to 0.65. Shift hue with value: lit sides lean warm, shadows lean toward blue or violet, as pixel artists do with hue shifting.
- **Texture and order:** Little. Soft bloom on emissive parts (Glare Bloom, low mix), a light vignette, no grain or grain under 0.1. No chromatic aberration.
- **Measure:** Palette adherence at least 85 % within Delta E 8; subject-to-ground luma difference at least 0.2; no hue drift of key colours between shots above Delta E 3.
- **Apply with:** `blender.render` (view transform, Color Balance, Glare), `sandbox.run` for a palette LUT. When
  emissive parts or a sun must roll off without turning hue, render `format` OPEN_EXR with the Standard view and
  finish the frames with `image.tonemap` (Tony McMapface), then grade the PNGs.

### Sound

- **Palette:** Family-film sound: real recordings made cleaner and bigger than life, plus pitched, musical effects. Woodwinds, pizzicato strings, mallets, light brass; a melody the characters could hum. Footsteps and props have character (a squeak, a boing) without turning into a cartoon.
- **Tempo and rhythm:** 100 to 140 bpm, bouncy; accents follow the animation's poses (score hits on the pose, a technique known as mickey-mousing, used lightly).
- **Mix and effects:** Streaming profile -16 LUFS or social -14. Bright, clean, little reverb on effects, medium hall on the score. Effects 4 to 8 dB under music, voice always on top. Tune pitched effects to the score's key.
- **Made with:** `music.midi` + `music.render` (VCSL woodwinds and mallets, pizzicato), `score.from_cuts`, `sound.design`, `foley.events`, `mix.build`. Library: VCSL, effects.

### Operations and skills used today

`blender.render`, `blender.preview`, `material.synth`, `human.build`, library models and textures, skills `render-box-procedural`, `render-box-blender`, `render-box-materials`.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One chunky bevelled object in four hues under a warm key and cool fill, one still.",
  "style": "Stylized 3D",
  "checks": [
    "the main shape reads at 160 px wide",
    "four to six hues cover 90 percent of pixels",
    "the key side is warmer than the fill side"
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
- `src/scene.py`: clears the startup scene, then adds a simple object from rounded primitives with every edge bevelled, colour ramps in place of textures, four hues and an accent, a warm key, a sky-blue fill, a 50 mm camera slightly above.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** hue clusters in `sandbox.run`; `measure.visual` against the reference board.

## Motion

24 fps. Smooth on ones with strong anticipation and overshoot, or stepped on twos for characters while the camera stays on ones. Camera moves are simple: slow push, gentle orbit, parallax slide.

## Production

This style follows the `animated-3d-film` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `bible`, `storyboard`, `animatic`, `edit`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Design with simple geometric shapes and negative space so the silhouette reads at a glance; check with `blender.preview`. | `blender.preview`, `measure.visual`, `sandbox.run` | `measure.visual`: `measure.visual` between consecutive frames shows no outline flicker above threshold |
| `assets` | Meshes too simple to support a distance-based outline or rim. | as the base stage | `blender.check`: closed meshes, applied scale and no missing textures |
| `layout` | Camera: focal length 35 to 85 mm, slight high angle. Default: 50 mm. | as the base stage | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `animation` | Plan timing as frame counts and spacing as distribution; change both together, then `blender.render` and `video.grade`. | `blender.render`, `video.grade` | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `lighting` | Build toon bands by mapping the dot of light and normal through a colour ramp, and let the light's colour tint the result. | `blender.render`, `measure.grade`, `measure.layout` | `measure.grade`: `measure.grade` places shadow hue within the brief's range |
| `compositing` | First and last frames from the First render world on `blender.preview`, judged before the whole piece is made. | `blender.preview`, `web.capture` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `sound` | Tempo and rhythm: 100 to 140 bpm, bouncy; accents follow the animation's poses (score hits on the pose, a technique known as mickey-mousing, used lightly). | `music.midi`, `music.render`, `score.from_cuts`, `sound.design` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: Khronos PBR Neutral when saturated chosen colours must survive real lighting; Standard for fully flat looks; AgX greys them. | `media.verify`, `blender.render`, `sandbox.run`, `measure.visual` | `media.verify`: `media.verify` reports the declared size and frames |

## Loop

**Look brief.** Stylized 3D adds these lines to `src/look.md`, each with a value: shape language, palette, surface, light, camera, motion. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes stylized 3d look right"}`; `docs_list {q: "what goes wrong with stylized 3d"}`; `docs_list {q: "how do I check stylized 3d is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Shrink the frame to 160 px wide: the main shapes and the focal point must still read; Count dominant hues with a palette extraction in `sandbox.run`: 4 to 6 clusters should cover over 90 percent of pixels; Compare a frame against the reference board with `measure.visual`. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: shrink the frame to 160 px wide: the main shapes and the focal point must still read · 2 the full palette, line and light on that still, check: count dominant hues with a palette extraction in `sandbox.run`: 4 to 6 clusters should cover over 90 percent of pixels · 3 motion at the look's own cadence (lookup), check: compare a frame against the reference board with `measure.visual` · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: word faces in a colour 3:1 from the backdrop (pick the darkest or lightest palette colour, not the nearest pastel).
- Shrink the frame to 160 px wide: the main shapes and the focal point must still read.
- Count dominant hues with a palette extraction in `sandbox.run`: 4 to 6 clusters should cover over 90 percent of pixels.
- Compare a frame against the reference board with `measure.visual`.
- Failure 1, looks like cheap realism: detail too fine and roughness too low. Fix by removing texture detail and enlarging bevels.
- Failure 2, muddy colour: too many hues or grey shadows. Fix by tinting shadows with the fill colour and limiting the palette.
- Failure 3, brush normals crawl in animation: the texture is mapped in screen or generated space. Fix by using Object coordinates.

## Not available yet

Blender extensions found on extensions.blender.org for this look, none in the worker image and none tried in background mode (GPL-3.0-or-later unless said, so usable only as extensions inside Blender): `brushstroke_tools` (Blender Studio painterly strokes), `cycles_tooner` (EEVEE toon to Toon BSDF for Cycles), `proceduraltiles` (shader node library), `dynamic_sky` and `custom_sky_texture` (procedural skies), `easy_clouds`.

- nodebpy or Geometry Script: write Geometry Nodes and shader trees as Python, so generators are source.
- Brushstroke Tools: stroke geometry laid on surfaces for a painted look.
- Building Tools, BagaPie, WFC 3D Generator: buildings, scatter and layout generators.
- Sapling Tree Gen and the low-poly tree generators: stylised trees by parameter.
- T3D GN Presets and b3dsdf: ready node groups for shapes and patterns.
- CloudRig: stylised character rigs.
- Blender Agent Skills 2.0: headless workflow notes to borrow.
- For the 2D and 3D mixed illustration sub-look: Croquis (to add); today: `blender.render`.
- For the Cozy room and soft pastel sub-look: Isometric Scene Setup (to add); today: `blender.render`.
- For the Feature-animation character look sub-look: CurioMesh (to add); today: `blender.render`.
- For the Ghibli-style foliage and backgrounds sub-look: Easy Clouds (to add); today: `blender.render`.
- For the Painterly 3D sub-look: Brushstroke Tools (to add); today: `blender.render` (Kuwahara node).
- For the Vinyl toy and plastic figure sub-look: today: `blender.render`.
- For the grade: lutgen-rs; LUT shelf; colour-science for the checks.

Not verified for this page:

- The foliage and hand-painted tutorials shade with Shader to RGB, which needs EEVEE. The Cycles substitutes here (constant ramp on a normal dot light vector, or emission) are my adaptation and were not rendered. Brush-normal values come from a Blender 4.x tutorial.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: The Khronos view advice comes from a Reddit thread, not a tutorial. Nothing was rendered.
- Sound: round-one record (articles); no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From arjun988/blender-skills: stylized-style, hand-painted-style, painterly-style (MIT).**
- **What they teach**: shape language as a declared constant per faction or subject (circle friendly, square stable, triangle dangerous), proportion push (head 25 to 40 percent of height for stylised figures, larger hands), a limited palette with intentional accents, silhouette first, and detail carried by texture, not micro-geometry.
- **Agent loop**: define the look (shape, proportion and palette named before modelling) and judge (`measure.visual` palette count; silhouette render through `blender.preview` with a flat black override).
- **Does not transfer**: thin on technique; pair with the toon section in `toon-and-cel.md` and the extensions below.

## Sources

- https://www.youtube.com/watch?v=UfSw6428bcc (procedural painterly shader, transcript read)
- https://www.youtube.com/watch?v=DEgzuMmJtu8 (anime-film trees, transcript read)
- https://www.youtube.com/watch?v=mNlL77U0IL8 (stylised materials from noise, transcript read)
- https://www.reddit.com/r/blender/comments/1gs0ee7/ and https://www.reddit.com/r/blender/comments/1rock0f/
- 2D and 3D mixed illustration: https://www.youtube.com/watch?v=BzTN2yTgTj0
- 2D and 3D mixed illustration: https://www.youtube.com/watch?v=UfSw6428bcc
- Cozy room and soft pastel: https://www.youtube.com/watch?v=dEGJeVnWZAA
- Cozy room and soft pastel: https://www.youtube.com/watch?v=yCHT23A6aJA
- Feature-animation character look: https://www.youtube.com/watch?v=f-mx-Jfx9lA
- Feature-animation character look: https://www.youtube.com/watch?v=pALSXEKQJ-U
- Ghibli-style foliage and backgrounds: https://www.youtube.com/watch?v=DEgzuMmJtu8
- Ghibli-style foliage and backgrounds: https://www.youtube.com/watch?v=PzfxM1SX2LM
- Painterly 3D: https://www.youtube.com/watch?v=s8N00rjil_4
- Painterly 3D: https://www.youtube.com/watch?v=gG7ZoP3fd1w
- Vinyl toy and plastic figure: https://www.youtube.com/watch?v=TumrA0XsX0A
- Vinyl toy and plastic figure: https://www.youtube.com/watch?v=1a9rwE39GUs
- Grade: https://www.youtube.com/watch?v=PNtMAxYaGyg
- Grade: https://www.reddit.com/r/blender/comments/1xtpqya/agx_vs_filmic_getting_saturaded_colors/
- Sound: https://en.wikipedia.org/wiki/Mickey_Mousing
- **Practice restated from** https://github.com/arjun988/blender-skills (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Stylized 3D", "stylised 3d", "world.render.json"
2. **Fix the look** (write shape language, palette, surface, light, camera, motion to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: Shrink the frame to 160 px wide: the main shapes and the focal point must still read · search: "pixar style", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Vinyl toy and plastic figure", "Cozy room and soft pastel"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/character.py`, `src/pieces/room.py`, `src/pieces/light.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build character** on its own branch (`src/pieces/character.py`: the character; rendered alone with the trunk's op and params) · ops `blender.preview`, `human.build`, `material.synth` · world `world_branch`, `world_change` · check: Count dominant hues with a palette extraction in `sandbox.run`: 4 to 6 clusters should cover over 90 percent of pixels · search: "stylized 3d character"
6. **Build room** on its own branch (`src/pieces/room.py`: the set; rendered alone with the trunk's op and params) · ops `blender.preview`, `human.build`, `material.synth` · world `world_branch`, `world_change` · check: Count dominant hues with a palette extraction in `sandbox.run`: 4 to 6 clusters should cover over 90 percent of pixels · search: "stylized 3d room"
7. **Build light** on its own branch (`src/pieces/light.py`: lights and camera; rendered alone with the trunk's op and params) · ops `blender.preview`, `human.build`, `material.synth` · world `world_branch`, `world_change` · check: Count dominant hues with a palette extraction in `sandbox.run`: 4 to 6 clusters should cover over 90 percent of pixels · search: "stylized 3d light"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render` · world `world_change` · check: every item under Checks, legible text included · search: "Stylized 3D grade", "Stylized 3D sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`character` builds `src/pieces/character.py`; `room` builds `src/pieces/room.py`; `light` builds `src/pieces/light.py` · merge order: room, then character, then light; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: palette and shape language are trunk's `src/look.md`; the `.blend` is rebuilt (`recompute`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Vinyl toy and plastic figure sub-look's values into `src/look.md`, take-b the Cozy room and soft pastel values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- https://github.com/h3r2tic/tony-mc-mapface (Tony McMapface, MIT or Apache-2.0: the display transform)
