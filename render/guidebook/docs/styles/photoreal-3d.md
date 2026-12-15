---
name: photoreal-3d
title: Photoreal 3D
description: A rendered picture a viewer takes for a photograph or a filmed shot: light, material and lens all behave as a camera would have recorded them.
aliases: photorealistic render, photo real, photoreal cgi, realistic 3d, looks like a photo, product render, archviz render, physically based render, cycles realism, hyperrealistic 3d, lifelike render, 真实感渲染, 写实渲染
not: Simplified shapes under real light belong to Stylized 3D; real footage with added elements belongs to Footage with VFX; captured places belong to Splat and scanned reality.
---

# Photoreal 3D

A rendered picture a viewer takes for a photograph or filmed shot. It works when light, material and lens all behave as a camera would have recorded them.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Archviz interior.** Level camera 18 to 24 mm with shift_y, sky through real windows, 512 samples with denoise, transmission bounces 8, white balance 5500 K, AgX. Also called interior render, architectural visualization. Differs by: Camera level (rotation X 90 degrees), height 1.2 to 1.5 m, lens 18 to 24 mm, `shift_y` for composition; Light enters through real openings: Sky Texture `MULTIPLE_SCATTERING` plus sun; no hidden fills; Cycles 512 samples, `transmission_bounces` 8, denoise on; Walls 0.1 to 0.3 m thick; skirting and bevels on every edge. Route: Cycles (works today): `blender.render` stills at 512 samples; walkthrough at 0.5 to 1 m per second; EEVEE (GPU machines, being built): previews only: screen tracing loses light from outside the view. Tell it apart by: Vertical lines stay vertical within 0.5 degrees; Brightest area is the window, not a lamp out of frame; Noise in corners below the denoiser threshold (compare 512 with 2048 samples).
- **Automotive studio.** Coat Weight 1 on metallic base, long strip lights reflected along body lines, dark cyclorama, 70 to 100 mm lens, low camera at wheel-hub height. Also called car render, car paint. Differs by: Paint: Metallic 1, roughness 0.3, Coat Weight 1, coat roughness 0.03; Two or three strip lights 4 to 6 m long placed so reflections run along the body lines; Dark cyclorama; world strength 0; Camera 70 to 100 mm at wheel-hub height (0.3 to 0.5 m). Route: Cycles (works today): `blender.render` at 256 to 512 samples; EEVEE (GPU machines, being built): works for turntables with `use_raytracing` on; reflections of off-screen strips need light probes. Tell it apart by: Reflections are unbroken ribbons from nose to tail; Background near black; car edges separated by a rim reflection; Tyres and glass are not pure black.
- **Clay and white-model render.** One grey material override (base 0.8, roughness 0.6), sky or dome light only, no textures; used for form review and as a look of its own. Also called clay render, ambient occlusion render, grey model. Differs by: One override material: base value 0.8, roughness 0.6, no textures; Light: sky dome only, or dome plus one soft key; Optional ambient occlusion multiplied in the compositor; Camera and framing as in the final shot. Route: Cycles (works today): `blender.render` at 64 to 128 samples; a view-layer material override does it in one line; EEVEE (GPU machines, being built): fine and fast for form review. Tell it apart by: Zero hue variation in the subject; Shadows are soft and contact shadows are visible; All objects present in the final are present here.
- **Macro and food close-up.** 100 mm lens at f/2.8 to f/5.6, focus distance under 0.3 m, Subsurface Weight 0.1 to 0.3 on organic matter, droplets as instanced spheres, soft top light. Also called macro shot, food render, hero close-up. Differs by: Lens 100 mm, f/2.8 to f/5.6, focus distance under 0.3 m; Subsurface Weight 0.1 to 0.3 on organic matter; Droplets: instanced spheres 1 to 4 mm with glass or water material; One large soft top light and a white bounce card. Route: Cycles (works today): `blender.render` at 512 samples (shallow focus needs more samples); EEVEE (GPU machines, being built): not advised: depth of field and subsurface are weaker. Tell it apart by: Sharp zone is under a third of the subject depth; Light passes through thin edges (visible subsurface glow); No fireflies in the blurred background.
- **Natural environment.** Scattered vegetation with three variants per species, sun at 10 to 25 degrees elevation, volume haze density 0.005 to 0.02, 35 mm lens, displacement only near camera. Also called realistic nature, forest scene, landscape. Differs by: Scatter with `GeometryNodeInstanceOnPoints`: three variants per species, scale 0.7 to 1.3, random rotation about Z; Sun elevation 10 to 25 degrees for long shadows; Volume haze: Principled Volume density 0.005 to 0.02 in a world-sized box; Lens 35 mm; displacement only within 10 m of the camera. Route: Cycles (works today): `blender.render` at 256 samples; volumes raise time sharply; EEVEE (GPU machines, being built): with `use_volumetric_shadows` for haze; fine for previews. Tell it apart by: Contrast falls with distance (far hills lighter than near); No visible repeat among neighbouring plants; Ground contact: no floating instances.
- **Night city and neon.** Emission strengths 5 to 30 on signs, wet ground roughness 0.05 to 0.2 with puddle mask, volume haze, exposure minus 1, Glare set to Bloom, 35 mm. Also called cinematic night street, neon signs, wet street. Differs by: Signs: Emission Strength 5 to 30 with saturated colour; Ground: roughness 0.05 to 0.2 driven by a noise puddle mask; Volume haze density about 0.01 so lights glow; Exposure minus 1; compositor Glare with Type Bloom; lens 35 mm. Route: Cycles (works today): `blender.render` at 256 samples with denoise, then `ffmpeg.run`; EEVEE (GPU machines, being built): a common choice for this look: ray tracing on, Glare Bloom in the compositor (there is no Bloom setting). Tell it apart by: Most of the frame is below 20 % brightness; Each sign has a visible coloured reflection on the ground; Glow radius stays under 5 % of frame width.
- **Studio product shot.** Seamless curved backdrop, three area lights (key 45 degrees, rim, top strip), 85 mm lens at f/8, roughness maps with fingerprints, 256 samples, no world light. Also called packshot, product render, studio lighting. Differs by: Backdrop: a plane bent into a sweep with a 0.5 m radius, same colour as the floor; Lights: three area lights; key 2 by 2 m at 45 degrees, rim behind at half power, top strip. World strength 0; Camera 85 mm, f/8, product fills 60 to 70 % of frame height; Cycles 256 samples, denoise on; AgX view transform. Route: Cycles (works today): `blender.render` with samples 256, then `ffmpeg.run` for a turntable encode; EEVEE (GPU machines, being built): for turntable previews only; reflections of off-screen lights are weaker. Tell it apart by: Background is one smooth tone with no visible horizon line; Exactly one soft shadow under the product; Highlights are long soft rectangles, not points.

## What makes it read

1. Real-world scale. A chair seat is 0.45 m high, a door 2.0 m. Wrong scale breaks depth of field and light falloff.
2. No perfectly sharp edge. Every hard edge carries a bevel of 0.5 to 3 mm with at least 2 segments.
3. Roughness is never one number. A greyscale imperfection map (smudges, dust, scratches) multiplies roughness so highlights break up.
4. Light has a source and a colour temperature: about 5,500 to 6,500 K for daylight, 2,700 to 4,500 K for lamps. No pure white lamps.
5. A wide-range view transform (AgX or Filmic). Standard clips highlights and looks like a game.
6. A physical lens: focal length 24 to 35 mm for rooms, 50 to 100 mm for products, an f-stop and a focus distance set on purpose.
7. Variation in every repeated thing: rotation, scale and colour jitter on instances; no visible tiling.
8. Clean image: no fireflies, noise below what the denoiser can remove without smearing texture.

## Define the look first

- Subject and scale: write the real dimensions. Default: metres, scene unit scale 1.
- Light: studio three-light, daylight interior, or outdoor sky. Default: an HDRI at strength 1 plus one key light.
- Time of day and colour temperature. Default: late morning, sun 5,500 K.
- Camera: focal length, height, f-stop. Default: 50 mm, eye or product height, f/4.
- Material list: each surface with base colour, roughness range, metal or not. Default: scanned PBR sets from the library.
- Motion: locked, slow push, or orbit. Default: a slow push of under 10 percent of subject distance.

## Build it

### Cycles route

Cycles is the only engine offered, which is the right one here.
1. Build geometry by script at real scale. Apply scale (`bpy.ops.object.transform_apply(scale=True)`) before any bevel, then add a Bevel modifier (width 0.001 to 0.003, segments 2 to 3, limit by angle 30 degrees) and a Weighted Normal modifier.
2. Materials: Principled BSDF with library PBR maps. Colour maps as sRGB; roughness, metallic and normal as Non-Color. Add an imperfection map through a Mix (Multiply) node into roughness, factor 0.3 to 0.6. For metals use the measured-metal node group if adopted (see Toolkits). `material.synth` makes tileable sets when the library has none.
3. World: an Environment Texture with a 4K or 8K HDRI from `library_search`. For interiors, restrict a second HDRI to glossy rays with a Light Path node (Is Glossy Ray as the mix factor) so reflections show a real exterior while a Sky Texture does the lighting; sun angle near 30 degrees softens window shadows.
4. Lamps. Product: a strong area light behind and above for edge highlights, a small hard area light on the far side for shadow shape, a large soft area light as fill; for glass, emission planes with a Gradient Texture through a spline Color Ramp. Interior: area lights at windows of 100 to 300 W, spot spread narrowed to 90 to 150 degrees, a Blackbody node on every lamp (4,500 K neutral-warm, 3,500 K warm).
5. Camera: set `lens`, `dof.use_dof = True`, `dof.focus_object`, `dof.aperture_fstop`. Keep verticals vertical in interiors (camera rotation X = 90 degrees, use `shift_y` to reframe).
6. Colour: `scene.view_settings.view_transform = 'AgX'`, look `None` or `AgX - Base Contrast`; correct exposure by plus or minus 1 stop. Add a compositor Glare node (bloom, low threshold mix) only for windows and practicals.
7. Render: `blender.preview` at 8 to 16 samples to judge light, then `blender.render` at 128 to 512 samples with `denoise: true`. Ask for `passes: true` when depth is needed for a later grade or comp.

### EEVEE route (GPU machines, being built)

Not the default for this style: Cycles stays the route for final frames. EEVEE is useful for layout previews and long turntables: `use_raytracing = True`, `ray_tracing_method = "SCREEN"`, `taa_render_samples` 64, `use_raytrace_refraction = True` on glass materials. Expect weaker indirect light and no true caustics. Names confirmed in the 5.3 release source; not rendered.

### In a page or shader

`web.capture` with a three.js scene (MeshPhysicalMaterial, an HDR environment, ACES or AgX tone mapping) reaches product-viewer realism, not interior realism. Use it for turntables that must also ship as a live page.

### On footage

Match the plate before rendering: `video.camera_solve` for the camera, `real2sim.fit_light` for light direction, then render with a shadow catcher and composite with `ffmpeg.run`.

### Notes that hold on every route

- Correct exposure on scene-linear data (the Exposure setting, or a compositor Exposure node before the view transform), and check with the False Color view before rendering.
- Order after the grade: bloom, halation and a very low chromatic aberration on linear light; then sharpen, vignette and grain in display space, grain last.
- A slight blue tint in the darkest tones reads more natural than neutral crushed black.
- When renders are cut with filmed or generated shots, leave Blender through AgX once and match in display space to the shot that cannot be re-rendered.
- A background beyond the modelled set is a matte painting (`matte.render`); it and the HDRI must share one declared sun azimuth.
- In 5.3 the Sky Texture types are `SINGLE_SCATTERING`, `MULTIPLE_SCATTERING`, `PREETHAM` and `HOSEK_WILKIE` (the older name Nishita is gone); the Glare node takes its type as an input named Type with the value Bloom, with Threshold, Strength and Size as inputs; a shadow catcher is `object.is_shadow_catcher`; view transforms shipped are AgX, Filmic, Standard, Khronos PBR Neutral and ACES.

- Liquid that pours or splashes (water into a glass, a product dropped into juice): `blender.render {extensions: ["flip_fluids_addon"]}` bakes FLIP Fluids in the script on GPU-tools machines; light it like glass (an HDRI and a back key) and render the surface mesh with a water or juice volume material. A still block that only falls can stay on `liquid: true`.

### Grade and finish

- **View transform:** Render scene-linear and view through AgX (look None or Medium High Contrast). Adjust exposure before the view transform, never after it.
- **Contrast:** Check with the False Color view first so the subject sits in the middle range. Blacks at 0.02 to 0.04; highlights roll off below 0.97. Order: exposure and contrast, then balance, then saturation.
- **Palette and saturation:** Natural. Mean saturation 0.25 to 0.45. Cool shadows and warm highlights by a small split (Color Balance: lift toward blue, gain toward orange, under 5 %). Give shadows a slight blue tint so they are not pitch black.
- **Texture and order:** On linear light: Glare node (Bloom, threshold near 1.0, mixed with Add at a low factor), halation, chromatic aberration at a very low value. Then in display space: sharpen, vignette, grain last at 0.15 to 0.3.
- **Measure:** Black 2nd percentile 0.02 to 0.05, white 99.9th under 0.97, clipped share under 0.5 %, shot-to-shot mean luma within 0.02 inside one light state.
- **Apply with:** `blender.render` (AgX, compositor), `sandbox.run` (`grade.py`, `lut3d`), `video.grade_match`, `video.frames`.

### Sound

- **Palette:** The real world, layered: an ambience bed for the place first, then sounds the scene itself would make (doors, steps, cloth, machines), then creative sounds added for feeling (whooshes on camera moves, risers into reveals, low hits). Score is orchestral or hybrid: strings, piano, low brass, sub pulses.
- **Tempo and rhythm:** 60 to 100 bpm, or free time that follows the cut. Leave silences: a quiet second before an impact makes the impact larger.
- **Mix and effects:** Film profile, -27 LUFS, true peak -2 dBTP; -14 for web. Wide dynamic range. Each material sounds like itself (glass rings, metal has weight). A room send sized to the set; sub-bass sweeteners at 30 to 60 Hz on large objects.
- **Made with:** `sound.cues`, `foley.events` from contacts, `sound.design`, `score.from_cuts`, `music.midi` + `music.render` (strings, piano, the library's grand), `sound.spatial`, `mix.build` profile film. Library: ambience and effects collections.

### Operations and skills used today

`blender.render`, `blender.preview`, `blender.check`, `material.synth`, `cad.build` for exact product shapes, `video.relight`, library HDRIs, textures and models.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One matte and one metal sphere on a grey ground under a sun and sky, one still.",
  "style": "Photoreal 3D",
  "checks": [
    "the grey sphere's lit side reads near middle grey",
    "the chrome sphere reflects the horizon",
    "shadows are present and soft-edged in proportion to the sun's angle"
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
- `src/scene.py`: clears the startup scene, then adds a ground plane, a grey 18 percent sphere, a chrome sphere, a sun with a small angle and a sky world, a 50 mm camera at eye height with depth of field off, and the AgX view transform.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** sample the grey sphere's value in `sandbox.run`; `measure.visual` against the reference board.

## Motion

24 or 25 fps on ones. Camera moves are slow and physically plausible: dolly, crane, orbit, with eased starts and stops over at least 12 frames. Motion blur on, shutter 0.5. No stepped timing.

## Production

This style follows the `animated-3d-film` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `bible`, `storyboard`, `animatic`, `edit`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Author materials as metallic or non-metal with base colour, roughness, normal and ambient occlusion maps; metals take their reflection colour from the surface texture ... | `material.synth`, `measure.layout`, `blender.check` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `assets` | Model to real scale in metres and bevel every edge so highlights have something to catch. | as the base stage | `blender.check`: closed meshes, applied scale and no missing textures |
| `layout` | Set focus deliberately: choose the f-stop and subject distance for the depth of field. | `measure.layout` | `measure.layout`: Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least ... |
| `animation` | Motion: locked, slow push, or orbit. Default: a slow push of under 10 percent of subject distance. | as the base stage | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `lighting` | Keep lighting energy-conserving: a surface may not return more light than it receives, so brighter reflection means less diffuse. | `blender.render`, `measure.grade` | `measure.grade`: Signature: run `measure.grade` with `style: "photoreal-3d"` on each still; it checks a clean render, no paper ... |
| `compositing` | First and last frames from the First render world on `blender.preview`, judged before the whole piece is made. | `blender.preview`, `web.capture`, `video.camera_solve`, `real2sim.fit_light` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `sound` | Tempo and rhythm: 60 to 100 bpm, or free time that follows the cut. Leave silences: a quiet second before an impact makes the impact larger. | `sound.cues`, `foley.events`, `sound.design`, `score.from_cuts` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | Grade to a reference photo with `video.grade_match` or check with `measure.grade`. | `video.grade_match`, `measure.grade`, `media.verify`, `blender.render` | `measure.grade`: `measure.grade` against a reference photo within the brief's delta |

## Loop

**Look brief.** Photoreal 3D adds these lines to `src/look.md`, each with a value: subject and scale, light, camera, material list, motion. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes photoreal 3d look right"}`; `docs_list {q: "what goes wrong with photoreal 3d"}`; `docs_list {q: "why does it not read as photoreal 3d"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `blender.check` passes with no missing textures and no unapplied scale; Read the frame histogram: under 1 percent of pixels clipped at white outside light sources; blacks not crushed below 2 percent of range in lit areas; Measure noise by rendering one frame at double samples and comparing with `measure.visual`. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: `blender.check` passes with no missing textures and no unapplied scale · 2 the full palette, line and light on that still, check: read the frame histogram: under 1 percent of pixels clipped at white outside light sources; blacks not crushed below 2 percent of range in lit areas · 3 motion at the look's own cadence (lookup), check: measure noise by rendering one frame at double samples and comparing with `measure.visual` · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "photoreal-3d"` on each still; it checks a clean render, no paper (`texture.grain` at most 0.4); physical light falloff (`tone.levels` at least 18); a real exposure range (`luma.contrast` at least 25); no drawn lines (`lines.density` at most 1); natural materials, not a saturated set (`hues.chroma_share` at most 30); light that falls off across surfaces, not flat cels (`tone.smooth_share` at least 0.8); continuous surfaces, no splat speckle (`tone.flat_share` at least 88). A take that fails it does not read as this style, however its colours look.
- Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least 3 % of the frame's short side (32 px at 1080), facing the camera within 20 degrees and never crossed by line work, grain or a finish; `measure.layout` reads it back (`P01_read`).
- `blender.check` passes with no missing textures and no unapplied scale.
- Read the frame histogram: under 1 percent of pixels clipped at white outside light sources; blacks not crushed below 2 percent of range in lit areas.
- Measure noise by rendering one frame at double samples and comparing with `measure.visual`.
- Failure 1, plastic look: roughness is uniform. Fix by adding the imperfection map and edge bevels.
- Failure 2, flat light: only the HDRI is lighting. Fix by adding a key light at 3 to 5 times the fill.
- Failure 3, burnt windows or black corners: exposure set for one zone. Fix by lowering sun strength, adding window area lights, and using AgX.

## Not available yet

- Metallic BSDF Plus: measured metals and alloys in one node group.
- BlenderProc: scripted object placement, physics drops and camera sampling.
- Infinigen: procedural nature and indoor scenes, as a source of generators.
- A.N.T. Landscape, Sapling Tree Gen, Real Snow, Erosion terrain: terrain and vegetation generators.
- Home Builder 5 and Archimesh: rooms, cabinets, doors and windows by parameters.
- DeepBump: normal maps from single colour images.
- MaterialX (Python): portable material definitions.
- For the Archviz interior sub-look: Archimesh, Sun Position (to add); today: `blender.render`.
- For the Automotive studio sub-look: today: `blender.render`.
- For the Clay and white-model render sub-look: today: `blender.render`.
- For the Macro and food close-up sub-look: today: `blender.render`.
- For the Natural environment sub-look: A.N.T. Landscape, Sapling Tree Gen, Easy Clouds (to add); today: `blender.render`.
- For the Night city and neon sub-look: today: `blender.render` > `ffmpeg.run`.
- For the Studio product shot sub-look: Mat-Baker (to add); today: `blender.render` > `ffmpeg.run`.
- For the grade: Spectral Film LUT stock shelf; film finish step; measure grade.

Not verified for this page:

- The tutorial values (three-light product set, interior light watts and angles, light temperatures) were spoken for Blender 4.x and were not rendered here on 5.3. The glossy-only HDRI trick is described from the tutorial, not tested. None of the to-add toolkits has been run in the worker image.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: values come from tutorials for other tools; nothing was rendered.
- Sound: tutorial transcript (ambience, scene sounds, creative sounds, silence). Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From shinyobjectz/raea/skills/blender/pack: blender-rendering, blender-time-of-day, blender-lighting-lookdev (each skill file declares MIT; the repository itself states no licence, so nothing is copied here: our own words only).**
- **Agent loop**: define the look (named time of day, view transform, preset), judge (grey card through `measure.visual`), add complexity (final preset only on the kept state).

**From arjun988/blender-skills: realistic-style (MIT).**
- Scale anchors to assert (door 2.03 to 2.13 m, eye height 1.6 to 1.7 m, hand width 0.08 to 0.1 m, brick 65 by 215 mm) and "always place a scale reference in the scene": add as `blender.check` assertions.

## Sources

- https://www.youtube.com/watch?v=WreZ_VKDn4M (product lighting, transcript read)
- https://www.youtube.com/watch?v=SaZOuHQROIg (photorealism checklist, transcript read)
- https://www.youtube.com/watch?v=0U49OwXJluE (interior lighting, transcript read)
- https://www.reddit.com/r/blender/comments/1uznax2/ (metals node group)
- Archviz interior: https://www.youtube.com/watch?v=DJRBv917CI0
- Archviz interior: https://www.youtube.com/watch?v=dLZEmfqob7k
- Automotive studio: https://www.youtube.com/watch?v=Idlll0N3EVk
- Automotive studio: https://www.youtube.com/watch?v=FZ-CeG8kPmo
- Clay and white-model render: https://www.youtube.com/watch?v=QnPIV_GFCnI
- Clay and white-model render: https://www.youtube.com/watch?v=rRKOj2ikcRM
- Macro and food close-up: https://www.youtube.com/watch?v=0OVEJVbklV0
- Macro and food close-up: https://www.youtube.com/watch?v=J6pbiOe7buY
- Natural environment: https://www.youtube.com/watch?v=SbKQEwGSS2M
- Natural environment: https://www.youtube.com/watch?v=md8mbgTEfIk
- Night city and neon: https://www.youtube.com/watch?v=4nPSwmwsa7g
- Night city and neon: https://www.youtube.com/watch?v=8eNN2Ep3Rqs
- Studio product shot: https://www.youtube.com/watch?v=5UCc3Z_-ibs
- Studio product shot: https://www.youtube.com/watch?v=4Uy2SzB-Kuk
- Grade: https://www.youtube.com/watch?v=vzbyoSbkc4Y
- Grade: https://www.youtube.com/watch?v=yRtsx51PW9M
- Grade: https://www.youtube.com/watch?v=Ln0Ub-HgNgA
- Grade: https://www.youtube.com/watch?v=fP2kn95pjQI
- Sound: https://www.youtube.com/watch?v=I66_LmOTlSk
- **Practice restated from** https://github.com/shinyobjectz/raea (each skill file declares MIT) , https://github.com/arjun988/blender-skills (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Photoreal 3D", "photorealistic render", "world.render.json"
2. **Fix the look** (write subject and scale, light, camera, material list, motion to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: Signature: run `measure.grade` with `style: "photoreal-3d"` on each still; it checks a clean render, no paper (`texture.grain` at most 0.4); physical light falloff (`tone.levels` at least 18); a real exposure range (`luma.contrast` at least 25); no drawn lines (`lines.density` at most 1); natural materials, not a saturated set (`hues.chroma_share` at most 30) · search: "photo real", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Studio product shot", "Macro and food close-up"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/hero.py`, `src/pieces/set.py`, `src/pieces/light.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build hero** on its own branch (`src/pieces/hero.py`: the hero model and materials; rendered alone with the trunk's op and params) · ops `blender.preview`, `material.synth` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "photoreal-3d"` on each still; it checks a clean render, no paper (`texture.grain` at most 0.4); physical light falloff (`tone.levels` at least 18); a real exposure range (`luma.contrast` at least 25); no drawn lines (`lines.density` at most 1); natural materials, not a saturated set (`hues.chroma_share` at most 30); light that falls off across surfaces, not flat cels (`tone.smooth_share` at least 0.8) · search: "photoreal 3d hero"
6. **Build set** on its own branch (`src/pieces/set.py`: set and dressing; rendered alone with the trunk's op and params) · ops `blender.preview`, `material.synth` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "photoreal-3d"` on each still; it checks a clean render, no paper (`texture.grain` at most 0.4); physical light falloff (`tone.levels` at least 18); a real exposure range (`luma.contrast` at least 25); no drawn lines (`lines.density` at most 1); natural materials, not a saturated set (`hues.chroma_share` at most 30); light that falls off across surfaces, not flat cels (`tone.smooth_share` at least 0.8) · search: "photoreal 3d set"
7. **Build light** on its own branch (`src/pieces/light.py`: lights and camera; rendered alone with the trunk's op and params) · ops `blender.preview`, `material.synth` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "photoreal-3d"` on each still; it checks a clean render, no paper (`texture.grain` at most 0.4); physical light falloff (`tone.levels` at least 18); a real exposure range (`luma.contrast` at least 25); no drawn lines (`lines.density` at most 1); natural materials, not a saturated set (`hues.chroma_share` at most 30); light that falls off across surfaces, not flat cels (`tone.smooth_share` at least 0.8) · search: "photoreal 3d light"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render`, `blender.check` · world `world_change` · check: every item under Checks, legible text included · search: "Photoreal 3D grade", "Photoreal 3D sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`hero` builds `src/pieces/hero.py`; `set` builds `src/pieces/set.py`; `light` builds `src/pieces/light.py` · merge order: set, then hero, then light; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: exposure and lens are trunk's `src/look.md`; the `.blend` is rebuilt (`recompute`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Studio product shot sub-look's values into `src/look.md`, take-b the Macro and food close-up values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
