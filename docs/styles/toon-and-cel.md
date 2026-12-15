---
name: toon-and-cel
title: Toon and cel
description: Three-dimensional or drawn pictures in two or three flat tones with a clean outline, so they read like hand-painted animation cels.
aliases: cel shaded, cel shading, cell shading, cellshaded, toon shader, toon shading, cartoon with outlines, outlined cartoon, comic book 3d, flat shading with lines, 2d looking 3d, two-tone shading, 卡通渲染, 赛璐璐风格
not: Impact frames, smears and limited-animation timing belong to Anime; soft gradients on simple shapes belong to Stylized 3D; flat fills with no shading and no depth belong to Flat vector.
---

# Toon and cel

3D or 2D drawn with flat tones and lines, as hand-painted animation cels are. Shading falls into two or three hard bands and an outline holds the shape.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Comic-print animation.** Halftone dots in shadows (cell 6 to 10 px), hatch lines on forms, colour-channel offset 2 to 4 px, animation on twos, ink lines on creases. Also called spider-verse style, halftone shading, misprint offset. Differs by: Halftone dots in shadow, cell 6 to 10 px, screen angle 45 degrees; Hatch lines on form shadows; Colour-channel offset 2 to 4 px at edges; On twos; ink lines on creases. Route: Cycles (works today): `blender.render` (tone, depth, normal passes) then `glsl.render` or `ffmpeg.run` for dots and offset; EEVEE (GPU machines, being built): tone pass in EEVEE, same second step. Tell it apart by: Dot pitch constant in screen space; Channel offset visible only at high-contrast edges; Holds of two frames.
- **Fighting-game 2D illusion.** Hand-edited or proxy-transferred normals, per-vertex shadow thresholds, animation on threes with no in-between blur, outline width by vertex group. Also called guilty gear style, arc system works look, edited normals. Differs by: Normals transferred from a simple proxy or edited by hand; Shadow threshold offset per vertex (vertex colour channel); Animation on threes, constant interpolation, no motion blur; Outline width from a vertex group on the Solidify modifier. Route: Cycles (works today): `blender.render` with Route A plus vertex-colour threshold offset; EEVEE (GPU machines, being built): Shader to RGB with the same vertex-colour offset. Tell it apart by: Face shadow shapes are clean bands with no crawling between frames; Poses hold for three frames; Outline thins to zero where the vertex group says so.
- **Game anime character shader.** Face shadow from a threshold map by light angle, ramp textures per material, metal matcap highlight, rim light from depth, thin coloured outline. Also called genshin shader, face shadow map, ramp texture. Differs by: Face shadow from a threshold map sampled by light angle; Ramp texture per material family; Metal highlight from a matcap; rim from depth or facing; Thin coloured outline (hull). Route: Cycles (works today): `blender.render` with emission-only materials computing light angle from a named light object; EEVEE (GPU machines, being built): the tutorial route; converters expect it. Tell it apart by: Nose shadow flips cleanly as the light crosses the centre line; Rim light on the side facing the light only; Outline colour is a darker hue of the fill.
- **Manga screentone.** Black and white only: threshold lighting to white, dot screentone at 45 degrees for mid tone, solid black shadow, lines 2 px. Also called manga shader, black and white toon, screentone. Differs by: Two inks: black and paper white; Mid tone as dot screentone at 45 degrees, pitch 5 to 8 px; Shadow cores solid black; Lines 2 px. Route: Cycles (works today): `blender.render` (grey tone pass and Freestyle) then `glsl.render` for the screentone; EEVEE (GPU machines, being built): tone pass only. Tell it apart by: Only two colours in the output; Screentone pitch constant across the frame; No moire at delivery size.
- **Thick-ink comic.** Outlines 3 to 6 px with interior ink strokes painted into textures, three flat tones, gritty hand-drawn texture detail kept. Also called borderlands style, comic book shader, ink outlines. Differs by: Outlines 3 to 6 px; interior ink strokes painted in textures; Three flat tones; Hand-drawn texture detail kept; Freestyle with silhouette, border and crease edges. Route: Cycles (works today): `blender.render` with Freestyle on; EEVEE (GPU machines, being built): Freestyle works the same; tones from Shader to RGB. Tell it apart by: Outline at least 3 px everywhere on the silhouette; Ink strokes appear inside forms, not only at edges; Three tones per material.
- **Two-tone cel.** One shadow step at ramp position 0.45 to 0.55, constant interpolation, Standard view transform, no bounce light, optional hull outline 1 to 3 px. Also called cel shading, toon shader, anime shading. Differs by: One shadow step: ramp stop at 0.45 to 0.55, constant interpolation; View transform Standard; `max_bounces` 0; Shadow colour is the base hue shifted cooler and 30 to 40 % darker, not grey; Optional hull outline 1 to 3 px. Route: Cycles (works today): `blender.render` with Route A (normal dot light, constant ramp, emission), 16 samples; EEVEE (GPU machines, being built): Diffuse into Shader to RGB into the ramp; reacts to all lights and cast shadows. Tell it apart by: Histogram of a flat-coloured object shows two peaks; Tone boundary is under 2 px wide; No gradients inside a tone.
- **Variable-weight line art.** Line as the main feature: weight varies 1 to 5 px with light or curvature, flat or no fill. Also called dynamic outlines, line art modifier, line weight. Differs by: Line weight 1 to 5 px driven by light or curvature; Fill flat or none; Freestyle line style with thickness modifiers, or Line Art modifier with a thickness vertex group. Route: Cycles (works today): `blender.render` with Freestyle or the Line Art modifier; EEVEE (GPU machines, being built): same line tools. Tell it apart by: Weight varies by at least a factor of 2 along a contour; No broken or doubled lines at creases; Fill, if any, is one tone.

## What makes it read

1. Tone count is fixed: 2 or 3 values per material, with a hard step. A visible gradient breaks the look.
2. The shadow tone is a chosen colour (hue-shifted, usually cooler and more saturated), not the base colour darkened to grey.
3. Lines have a set width, 1.5 to 4 px at 1080p, and a set colour. Width may taper but never flickers.
4. No physical highlights. A highlight, when present, is a hard-edged shape.
5. Colours are not altered by the view transform: the hex values chosen are the hex values rendered.
6. Faces shade cleanly: no shadow crawling across the nose or mouth as the head turns.
7. Shadows cast by one object on another are either absent or hard-edged.

## Define the look first

- Tones per material: 2 or 3. Default: 2.
- Shadow rule: hue shift and value drop. Default: shift 15 degrees toward blue, value times 0.65.
- Line: width in pixels, colour, where (silhouette only, or silhouette plus creases). Default: 2.5 px, near-black, silhouette plus sharp creases.
- Light direction for the tone split. Default: from upper left, 45 degrees.
- Cast shadows: on or off. Default: off for characters, on for ground contact.
- Motion: twos or ones. Default: twos for characters.

## Build it

Default finish on every 3D route: `image.cel_ink` with the object-ID matte as `regions` (tones 2, line_px 2.5, silhouette 1.4, line_colour 141414); it gives flat tones and black ink when Freestyle draws nothing.

### Cycles route

`blender.preview` and `blender.render` draw with Cycles today; EEVEE for GPU machines is being built. The usual tutorial route (Diffuse BSDF into Shader to RGB into a Color Ramp) needs EEVEE and does not work. Use one of these Cycles routes.

Route A, light-independent cel (the default; exact colours, no noise):
1. In each material, take the Geometry node's Normal and a Vector Math (Dot Product) with a fixed light direction, supplied as a value driven from an empty's rotation so all materials share it.
2. Feed the result through a Color Ramp set to Constant with the stop at 0.0 to 0.2 (two tones) or two stops (three tones). Ramp colours are the light and shadow hex values.
3. Plug the ramp into an Emission shader, strength 1. Set world strength to 0 and light path bounces to 0.
4. `scene.view_settings.view_transform = 'Standard'`, look None. Render at 16 to 32 samples; emission has no noise, samples only smooth edges.
5. For faces, add a Data Transfer modifier (after the Armature modifier) copying custom normals from a simple smooth proxy head, so the split is a clean curve.

Route B, lit toon (real cast shadows):
1. Use the Toon BSDF, component Diffuse, size 0.5 to 0.7, smooth 0.0 to 0.05. Add a second Toon BSDF, component Glossy, size 0.1 to 0.2, for a hard highlight.
2. One sun, strength 3 to 5, angle 0 to 1 degree for hard shadows. World a flat colour at 0.3 to 0.6 to set the shadow tone. Diffuse bounces 0.
3. Standard view transform. Render at 64 to 128 samples with denoise. Tones depend on light strength, so set colours by test render, not by hex.

Outlines, three options:
- Inverted hull: Solidify modifier, offset 1, flip normals on, thickness 0.002 to 0.01 by scale, material offset pointing at an outline material in the last slot. In Cycles the outline material must hide its back faces itself: mix a Transparent BSDF with an Emission of the line colour, using the Geometry node's Backfacing output as the factor. A vertex group as the Solidify factor thins the line on small parts.
- Freestyle: `scene.render.use_freestyle = True`, line thickness 2 to 3 px, edge types silhouette, border and crease. It runs with Cycles on the CPU and adds time per frame.
- Line Art modifier on a Grease Pencil object, for drawn strokes with thickness modifiers.

Screen tone and hatching: render the tone as above, then apply dots or lines in a second step (see the Pen-and-ink and engraving style), or use a Voronoi Texture in Window coordinates compared with the tone through a Math (Greater Than) node inside Route A.

### EEVEE route (GPU machines, being built)

This is the engine the look is usually made in. Diffuse BSDF into Shader to RGB (`ShaderNodeShaderToRGB`, EEVEE only) into a constant Color Ramp gives lit cel tones that react to every light and to cast shadows, which Route A in Cycles cannot do. Turn ray tracing off (`use_raytracing = False`) and set `scene.eevee.use_shadows = True` with `light.use_shadow_jitter = False` for hard cel shadows. The inverted hull uses `use_backface_culling = True` on the outline material instead of the Backfacing mix (the Backfacing mix is the Cycles trick). Freestyle and the Line Art modifier work with both engines. Light Path tricks are Cycles only. View transform Standard, as on Cycles. Set `scene.render.engine = "BLENDER_EEVEE"` (the only EEVEE name in 5.3; `BLENDER_EEVEE_NEXT` is gone). Quality is `scene.eevee.taa_render_samples` (16 to 64). There is no Bloom setting (`use_bloom` does not exist): use the compositor Glare node with Type set to Bloom. Ambient occlusion and screen-space reflection switches are gone too; `scene.eevee.use_raytracing` with `ray_tracing_method` `SCREEN` or `PROBE` replaces them. Shadows are per light (`light.use_shadow`, `use_shadow_jitter`, `shadow_jitter_overblur`) and per object (`visible_shadow`), with `scene.eevee.use_shadows`, `shadow_ray_count` and `shadow_step_count` for the scene. Materials choose `surface_render_method` `DITHERED` or `BLENDED`, and `use_backface_culling`. The Cycles route above stays the one that works today and on CPU machines. Names confirmed in `rna_scene.cc`, `rna_material.cc` and `rna_light.cc` of the 5.3 release source; not rendered.

### In a page or shader

`web.capture` with three.js MeshToonMaterial and a 2- or 3-step gradient map with nearest filtering, plus an outline pass or back-face hull. `glsl.render` for pure 2D shader cel effects. `svg.render` or `lottie.render` for the flat vector cartoon sub-look.

### On footage

Posterise and outline footage with `ffmpeg.run` (edge detection plus palette reduction) for a rough cel effect; `video.segment` isolates the subject first. This is an effect, not true cel animation.

### Notes that hold on every route

- Exact names: Toon BSDF is `ShaderNodeBsdfToon` with `component` `DIFFUSE` or `GLOSSY` and inputs Color, Size, Smooth; the constant ramp is `ShaderNodeValToRGB` with `color_ramp.interpolation = "CONSTANT"`; the Geometry node is `ShaderNodeNewGeometry` (outputs Normal, Backfacing); zero bounces is `scene.cycles.max_bounces = 0`; Solidify uses `offset`, `use_flip_normals`, `material_offset`, `vertex_group`; Freestyle line sets use `select_silhouette`, `select_border`, `select_crease` and `scene.render.line_thickness`; the Line Art modifier is `GreasePencilLineartModifier`.
- `ShaderNodeShaderToRGB` exists but still works in EEVEE only, whose engine name in 5.3 is `BLENDER_EEVEE`.

### Grade and finish

- **View transform:** Standard. A filmic view changes the flat fills.
- **Contrast:** Set by the two or three shade steps, not by a curve. Colour the shadows in lighting: warm key, cool shadowless fill, dark tinted world.
- **Palette and saturation:** Flat fills from a colour model sheet; fills must match exactly between cuts (Delta E under 2). Saturation 0.5 to 0.75.
- **Texture and order:** Additive only: diffusion glow (blur a copy, screen at 10 to 25 %), light wrap near bright backgrounds, a gradient tint for time of day (multiply, dark at the bottom). No grain inside fills.
- **Measure:** Fill colours against the model sheet; number of distinct fill colours per character; line colour constant.
- **Apply with:** `blender.render` (Standard, Freestyle, compositor blur and mix), `web.capture` for 2D, `sandbox.run`.

### Sound

- **Palette:** Classic cartoon kit: slide whistle for rises and falls, boings, bonks, zips, a temple block for footsteps, cymbal crashes for impacts, pizzicato tiptoes. Choose one of two manners and stay in it: realistic effects that do not draw attention, or openly funny ones. Small-band or orchestral score that mirrors the action.
- **Tempo and rhythm:** 120 to 160 bpm, with rests where a pose is held. Effects land on the frame of contact, never after it.
- **Mix and effects:** Dry and close, mono-centred effects, almost no reverb. Layer two or three sources for any big event (a blast is a shot plus a cannon plus debris). Vary repeated sounds a little each time; identical copies sound pasted. -14 LUFS.
- **Made with:** `sound.design` (pitch sweeps for whistles and zips), `sound.patch`, `music.midi` + `music.render` (pizzicato, xylophone, brass), `foley.events`, `mix.build`. Library: VCSL percussion.

### Operations and skills used today

`blender.render`, `blender.preview`, `puppet.render`, `svg.render`, `lottie.render`, `glsl.render`, `web.capture`, `human.build`.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One object in two flat bands with a dark outline, one still.",
  "style": "Toon and cel",
  "checks": [
    "two tone bands on each colour and a hard edge between them",
    "the outline is unbroken around the silhouette",
    "no gradient inside a band"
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
- `src/scene.py`: clears the startup scene, then adds a simple object with a Toon BSDF material (two steps, no smooth gradient), outlines from an inverted-hull copy (Solidify with flipped normals and a black emission material), one sun, and the Standard view transform.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** count tones per colour in `sandbox.run`; follow the outline on a crop.

## Motion

24 fps output. Characters on twos (12 drawings a second) with held poses; fast actions on ones. Camera and effects stay on ones. Step by constant interpolation or a stepped modifier on animation curves. Smears and impact holds belong to the Anime style.

## Production

This style follows the `animated-3d-film` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `bible`, `storyboard`, `animatic`, `assets`, `edit`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Paint a threshold offset into vertex colour and edit normals, instead of normal maps, so small surface noise never makes blotches. | `blender.preview`, `measure.visual`, `measure.layout` | `measure.visual`: `measure.visual` shows no line flicker between held frames |
| `layout` | Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least 3 % of the frame's short side (32 px at 1080), facing the ... | `measure.layout` | `measure.layout`: Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least ... |
| `animation` | Animate limited: fewer, information-rich frames with held key poses, posed frame by frame rather than simulated. | as the base stage | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `lighting` | Make lighting a step function of normal against light: lit inside the angle threshold, shadow outside, with both colours chosen by hand. | `blender.render` | `measure.grade`: Fill colours against the model sheet; number of distinct fill colours per character; line colour constant. |
| `compositing` | First and last frames from the First render world on `blender.preview`, judged before the whole piece is made. | `blender.preview`, `video.steady_style`, `blender.render`, `web.capture` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `sound` | Tempo and rhythm: 120 to 160 bpm, with rests where a pose is held. Effects land on the frame of contact, never after it. | `sound.design`, `sound.patch`, `music.midi`, `music.render` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: Standard. A filmic view changes the flat fills. | `blender.render`, `web.capture`, `sandbox.run`, `measure.grade` | `measure.grade`: Signature: run `measure.grade` with `style: "toon-and-cel"` on each still; it checks ink lines on the ... |

## Loop

**Look brief.** Toon and cel adds these lines to `src/look.md`, each with a value: tones per material, shadow rule, line, cast shadows, motion. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes toon and cel look right"}`; `docs_list {q: "what goes wrong with toon and cel"}`; `docs_list {q: "how do I check toon and cel is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Count distinct colours inside one material's mask (use `passes: true` for object ids): Route A must give exactly the ramp colours plus edge blends; Measure line width on a silhouette edge at three depths; it should stay within 1 px; Step through 24 frames of a head turn and watch the face terminator. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: count distinct colours inside one material's mask (use `passes: true` for object ids): Route A must give exactly the ramp colours plus edge blends · 2 the full palette, line and light on that still, check: measure line width on a silhouette edge at three depths; it should stay within 1 px · 3 motion at the look's own cadence (lookup), check: step through 24 frames of a head turn and watch the face terminator · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "toon-and-cel"` on each still; it checks ink lines on the silhouette and creases (`lines.density` 0.8 to 6); near-black ink (`lines.luma` at most 14); flat cel tones, no ramps (`tone.levels` at most 22); clean paint, no paper (`texture.grain` at most 0.15). A take that fails it does not read as this style, however its colours look.
- Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least 3 % of the frame's short side (32 px at 1080), facing the camera within 20 degrees and never crossed by line work, grain or a finish; `measure.layout` reads it back (`P01_read`).
- Count distinct colours inside one material's mask (use `passes: true` for object ids): Route A must give exactly the ramp colours plus edge blends.
- Measure line width on a silhouette edge at three depths; it should stay within 1 px.
- Step through 24 frames of a head turn and watch the face terminator.
- Failure 1, soft gradients: Shader to RGB was used or the ramp is Linear. Fix with Route A and a Constant ramp.
- Failure 2, outline shows as a black shell: back faces of the hull are visible. Fix with the Backfacing transparent mix.
- Failure 3, washed colours: AgX or Filmic is active. Fix by setting Standard.

## Not available yet

- CyclesTooner: converts EEVEE toon materials on avatars to Toon BSDF for Cycles and adds hull outlines.
- Crosshatch: hatch passes and render-pass setup for ink looks.
- VecBake: bakes 3D to flat vector shapes (SVG) for the flat cartoon sub-look.
- nijiGPen: 2D operations on Grease Pencil strokes.
- MikuMikuToon and Paper Zhu Anime Helper: one-click toon setups; EEVEE-based, so useful only once EEVEE is live.
- EEVEE in the Blender render and preview operations (being built for GPU machines): makes the common tutorial route and most shared toon shaders work unchanged.
- For the Comic-print animation sub-look: Crosshatch (to add); today: `blender.render` > `glsl.render` or `ffmpeg.run`.
- For the Fighting-game 2D illusion sub-look: CyclesTooner, Stepped Animation (to add); today: `blender.render`.
- For the Game anime character shader sub-look: CyclesTooner (to add); today: `blender.render`.
- For the Manga screentone sub-look: Crosshatch (to add); today: `blender.render` > `glsl.render`.
- For the Thick-ink comic sub-look: Freestyle SVG Exporter (to add); today: `blender.render` with Freestyle.
- For the Two-tone cel sub-look: CyclesTooner (to add); today: `blender.render`.
- For the Variable-weight line art sub-look: Freestyle SVG Exporter (to add); today: `blender.render` with Line Art or Freestyle.
- For the grade: lutgen-rs; colour-science; measure grade with a palette target.

Not verified for this page:

- Route A and the Backfacing hull material are standard Cycles node logic but were not rendered here. Freestyle and Line Art timing on the workers is unknown. Outline and cel settings come from tutorials made for EEVEE on Blender 4.x.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: values come from tutorials for other tools; nothing was rendered.
- Sound: tutorial transcript (two manners, layering, variation). Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From shinyobjectz/raea/skills/blender/pack/blender-stylized-npr/SKILL.md (each skill file declares MIT; the repository itself states no licence, so nothing is copied here: our own words only).**
- 2. **Band values**: 2 bands for classic anime, 3 adds a mid band about 0.45 above the threshold; edge softness about 0.02 (0 aliases); shadow tint multiplies base colour and should be cool and saturated, near (0.6, 0.55, 0.75), never grey.
- 3. **View transform Standard** for toon, because AgX and Filmic desaturate flat colour; the chosen albedo is the pixel only under Standard.
- 5. **Faces**: transfer custom normals from an ellipsoid proxy with a Data Transfer modifier masked by a face vertex group, so face shadows stop looking blotchy.
- 6. **Pitfalls**: apply scale before the hull; bloom and ambient occlusion fight the flat look; in the scene model, bands shift with light energy, so move the threshold and not the lamp.
- **Agent loop**: define the look (band count, tint, outline kinds, view transform), write source, judge (`measure.visual`: count distinct tone bands on a lit sphere; edge width in pixels), add complexity (hull, then Line Art for inner lines).

**From https://www.youtube.com/watch?v=7Pi5AUwyIJU (cited; nothing copied).**
- **What it teaches**: A toon shader that keeps coloured light. TheSicklyWizard, 261k views.
  - The usual chain (diffuse, Shader to RGB, Color Ramp) loses coloured light: a ramp takes one number, so the light's colour is flattened to grey before banding.
  - Better: Shader to RGB, then Separate Color in HSV, a stepped Float Curve on the value only, then Combine Color in HSV. Bands form in brightness; the light's hue and saturation pass through.
  - A stepped RGB Curves node also keeps colour, but bands each channel apart and can look muddy where lights mix.
  - Put a Principled shader in front in place of the diffuse one and the same quantiser gets roughness, specular and normal maps.
  - EEVEE only, since Shader to RGB does not exist in Cycles.
- **Operations**: `blender.render` with the EEVEE engine on a GPU machine.
- **Agent loop**: write source, judge (a coloured light changes the lit band's hue; the count of bands stays the same).
- **Does not transfer**: nothing.

## Sources

- https://www.youtube.com/watch?v=9yhfjM0d45s and https://www.youtube.com/watch?v=3RhGY9U4z8A (outline methods, transcripts read)
- https://www.youtube.com/watch?v=zO9FyUPv3v4 (comic shader, transcript read)
- https://www.youtube.com/watch?v=kU9paK3H374 (anime face shading, transcript read)
- https://www.reddit.com/r/blender/comments/polpjw/
- Comic-print animation: https://www.youtube.com/watch?v=c2H8VdyiXLY
- Comic-print animation: https://www.youtube.com/watch?v=XfcOLjF7EY8
- Fighting-game 2D illusion: https://www.youtube.com/watch?v=234m7y8D3cE
- Fighting-game 2D illusion: https://www.youtube.com/watch?v=tWcaQ3gCbUU
- Game anime character shader: https://www.youtube.com/watch?v=JdCGi2R4-Ug
- Game anime character shader: https://www.youtube.com/watch?v=iSPU-RaLxrU
- Manga screentone: https://www.youtube.com/watch?v=2ZR5XIjBmho
- Manga screentone: https://www.youtube.com/watch?v=7Pi5AUwyIJU
- Thick-ink comic: https://www.youtube.com/watch?v=XsywSvBG4t8
- Thick-ink comic: https://www.youtube.com/watch?v=2ZR5XIjBmho
- Two-tone cel: https://www.youtube.com/watch?v=hBztmFHkNQo
- Two-tone cel: https://www.youtube.com/watch?v=AtetvOEcZt8
- Variable-weight line art: https://www.youtube.com/watch?v=-urA3hqzF30
- Variable-weight line art: https://www.youtube.com/watch?v=9yhfjM0d45s
- Grade: https://www.youtube.com/watch?v=tbWBIT28Zts
- Grade: https://www.youtube.com/watch?v=MN518F3vOvE
- Sound: https://www.youtube.com/watch?v=JqTKEpVzykw
- **Practice restated from** https://github.com/shinyobjectz/raea (each skill file declares MIT)
- **Practice restated from** https://www.youtube.com/watch?v=7Pi5AUwyIJU (cited; nothing copied)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Toon and cel", "cel shaded", "world.render.json"
2. **Fix the look** (write tones per material, shadow rule, line, cast shadows, motion to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: Signature: run `measure.grade` with `style: "toon-and-cel"` on each still; it checks ink lines on the silhouette and creases (`lines.density` 0.8 to 20); near-black ink (`lines.luma` at most 14); flat cel tones, no ramps (`tone.levels` at most 17); clean paint, no paper (`texture.grain` at most 0.15) · search: "cel shading", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Two-tone cel", "Variable-weight line art"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/character.py`, `src/pieces/set.py`, `src/pieces/lines.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build character** on its own branch (`src/pieces/character.py`: the character and its ramp; rendered alone with the trunk's op and params) · ops `blender.preview`, `human.build` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "toon-and-cel"` on each still; it checks ink lines on the silhouette and creases (`lines.density` 0.8 to 6); near-black ink (`lines.luma` at most 14); flat cel tones, no ramps (`tone.levels` at most 17); clean paint, no paper (`texture.grain` at most 0.15) · search: "toon character"
6. **Build set** on its own branch (`src/pieces/set.py`: the set; rendered alone with the trunk's op and params) · ops `blender.preview`, `human.build` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "toon-and-cel"` on each still; it checks ink lines on the silhouette and creases (`lines.density` 0.8 to 6); near-black ink (`lines.luma` at most 14); flat cel tones, no ramps (`tone.levels` at most 17); clean paint, no paper (`texture.grain` at most 0.15) · search: "toon set"
7. **Build lines** on its own branch (`src/pieces/lines.py`: line art settings; rendered alone with the trunk's op and params) · ops `blender.preview`, `human.build` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "toon-and-cel"` on each still; it checks ink lines on the silhouette and creases (`lines.density` 0.8 to 6); near-black ink (`lines.luma` at most 14); flat cel tones, no ramps (`tone.levels` at most 17); clean paint, no paper (`texture.grain` at most 0.15) · search: "toon lines"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render` · world `world_change` · check: every item under Checks, legible text included · search: "Toon and cel grade", "Toon and cel sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`character` builds `src/pieces/character.py`; `set` builds `src/pieces/set.py`; `lines` builds `src/pieces/lines.py` · merge order: set, then character, then lines; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: ramp steps and line width are trunk's `src/look.md`; the `.blend` is rebuilt (`recompute`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Two-tone cel sub-look's values into `src/look.md`, take-b the Variable-weight line art values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
