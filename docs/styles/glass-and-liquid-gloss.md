---
name: glass-and-liquid-gloss
title: Glass and liquid gloss
description: Transparent and wet-looking surfaces that bend what is behind them, with bright thin highlights and soft coloured shadows, from interface liquid glass to 3D glass, gel and liquid.
aliases: liquid glass, glassmorphism, frosted glass, refraction, caustics, liquid chrome, chrome blob, iridescent, holographic, dispersion glass, product splash, glossy liquid, 玻璃质感, 液态玻璃, 毛玻璃, glass bottle, refractions, splashes
not: Opaque soft bodies and cloth belong to Abstract 3D motion design; a believable product photograph belongs to Photoreal 3D.
---

# Glass and liquid gloss

Transparent and wet-looking surfaces that bend what is behind them, with bright thin highlights and soft coloured shadows. It covers the flat "liquid glass" of interfaces and the 3D glass, gel and liquid of product films.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Dispersion glass object.** Thick glass with Transmission Dispersion Scale 0.2 to 1, IOR 1.45 to 1.6, dark gradient set, small bright lights for spectral edges. Also called rainbow glass, prism glass, glass logo. Differs by: Transmission Weight 1, Roughness 0, IOR 1.45 to 1.6, Transmission Dispersion Scale 0.2 to 1; Dark gradient set, two small bright lights, one large soft back light; 256 or more samples with denoise; transmission bounces 12. Route: Today: `blender.render` (Cycles); EEVEE route (GPU machines, being built): Not in EEVEE: no dispersion there. Tell it apart by: Coloured fringes present at glass edges: hue spread over 60 degrees in edge pixels; Interior noise low after denoise; Object has thickness: closed mesh with positive volume in `blender.check`.
- **Glassmorphism.** Flat frosted cards: blur 16 to 40 px, white fill at 10 to 25 percent, 1 px light border, no edge bending. Also called frosted glass ui, blurry glass cards, glass morphism. Differs by: Blur 16 to 40 px, fill white at 10 to 25 percent, border 1 px white at 30 percent; No edge bending and no highlights that move; Colourful blurred shapes behind, or it reads as grey cards. Route: Today: `web.capture` or `web.snapshot`. Tell it apart by: Background behind cards is blurred, not bent: rim equals interior blur; Text contrast 4.5 to 1; At least two hues visible through each card.
- **Iridescent and holographic film.** Thin Film Thickness 300 to 700 nm on glass or metal, colour shifting with view angle, slow rotation to show it. Also called holo foil, pearlescent, soap bubble. Differs by: Thin Film Thickness 300 to 700 nm, Thin Film IOR 1.3 to 1.5; Slow rotation of 30 to 90 degrees so colour travels; Dark or neutral set. Route: Today: `blender.render` (Cycles); EEVEE route (GPU machines, being built): Thin film support in EEVEE was not checked. Tell it apart by: Hue at a fixed surface point changes by over 40 degrees across the rotation; Colour bands follow curvature, not texture coordinates; Base stays readable: logo or shape recognisable.
- **Liquid chrome.** Metallic 1, roughness 0.02 to 0.1, high-contrast studio environment, soft melted geometry; no transmission. Also called chrome text, y2k chrome, melted metal type. Differs by: Metallic 1, Roughness 0.02 to 0.1, Base Color near white or tinted; High-contrast studio environment with hard-edged light cards; Smooth, melted geometry: subdivision 3, no sharp creases. Route: Today: `blender.render`; EEVEE route (GPU machines, being built): Works with ray tracing on; reflections limited to what is on screen plus the world. Tell it apart by: Highlights clip to white on under 3 percent of pixels; Reflections show at least three distinct light shapes; No transmission: nothing visible through the object.
- **Liquid glass interface.** Panels that bend the backdrop at their edges (displacement 20 to 60 px in a 12 px rim), blur 8 to 20 px, specular edge line, saturation 1.4. Also called apple liquid glass, liquid glass ui, glass buttons. Differs by: Backdrop blur 8 to 20 px plus edge displacement 20 to 60 px in a 12 px rim; Specular edge line 1 px at 40 to 60 percent white; saturation 1.4 behind the panel; Panel radius 20 to 32 px; motion eases over 300 to 500 ms. Route: Today: `web.capture` (backdrop-filter plus SVG displacement). Tell it apart by: Content behind the panel is visibly bent at the rim: edge pixels differ from a plain blur by more than 10 percent; Text on the panel passes contrast 4.5 to 1; The panel moves over changing content in the clip.
- **Product splash.** Liquid simulated at 120 samples a second, shown at 24; IOR 1.33, back light, dark or brand-colour set, product sharp. Also called liquid splash ad, ice cube splash, pour shot. Differs by: Simulate at 120 samples a second, play at 24; IOR 1.33; absorption tint for juice or milk; back light and dark cards; Mantaflow particle radius 0.65; resolution 96 to 128 for the hero. Route: Today: `blender.render` (liquid) or `particles.batch`, a surfacing step (not available yet), then `blender.render`; EEVEE route (GPU machines, being built): Not suited: liquid needs refraction of what is behind it. Tell it apart by: Liquid volume within 10 percent across the shot (the service's own check); Product label legible in the hero frame; Droplets have highlights: specular pixels on over 30 percent of droplets.

## What makes it read

1. Something worth refracting sits behind the glass: a gradient, text or a pattern. Glass over a flat colour reads as a grey shape.
2. Refraction bends more at the edges than at the centre. The middle of a panel is nearly undistorted; the outer 10 to 20 percent is strongly displaced.
3. A thin bright rim, 1 to 2 pixels at 1080p, on the side facing the light, and a fainter one on the opposite inner edge.
4. Highlights are shapes, not dots: the reflection of a rectangular soft box or a window, with a sharp edge.
5. Colour splits slightly at edges only (red and blue offset by 1 to 3 pixels, or a dispersion setting in 3D). Across the whole surface it looks like a broken lens.
6. Shadows are light and coloured. Glass casts a soft shadow with a bright caustic patch inside it, tinted by the glass.
7. Roughness is zero or frosted on purpose (0.15 to 0.35 with a blurred background). Values between 0.03 and 0.1 read as dirty.
8. Shapes are thick and rounded. Corner radius at least 20 percent of the short side; in 3D, wall thickness you can see.

## Define the look first

- **Flat or 3D**: default flat for interface and type work, 3D for products and objects.
- **Background**: default a two- or three-colour mesh gradient with large soft blobs, saturated enough to show through.
- **Tint**: default clear with a 5 to 10 percent white fill; tinted glass takes one brand colour.
- **Clear or frosted**: default clear for hero objects, frosted for panels that carry text.
- **Light shape**: default one tall rectangular soft box, upper left.
- **Motion**: default springy scale and merge for flat; slow rotation of object or light for 3D.
- **Index of refraction**: glass 1.45 to 1.52, water 1.33, gel 1.35 to 1.4, diamond-like sparkle 2.0 and above.

## Build it

### Cycles route

1. Cycles only for hero glass. Principled BSDF: transmission weight 1, roughness 0, IOR 1.45 to 1.52. Give the mesh real thickness (Solidify) and bevelled edges.
2. Raise light path bounces: total 16 to 32, transmission 16 to 24, glossy 8 to 12. Too few bounces turn stacked glass black.
3. Tint through thickness with a Volume Absorption node (density 0.5 to 5, colour the tint) rather than base colour, so thick parts are darker.
4. Dispersion: where the Principled BSDF has no dispersion input, mix three glass shaders (red, green, blue) with IOR values 0.01 to 0.02 apart using Add Shader nodes.
5. Caustics: enable shadow caustics on the light, "cast shadow caustics" on the glass object and "receive shadow caustics" on the floor (in Python: `light.cycles.is_caustics_light`, `object.cycles.is_caustics_caster`, `object.cycles.is_caustics_receiver`) (Cycles 3.2 and later), with a small bright light. Otherwise fake them with a projected caustic texture on the floor at low opacity.
6. Light with large emissive planes or a studio HDRI from the library, because glass shows its surroundings. Put a dark card on one side so edges are defined by a dark line as well as a bright one.
7. Samples 256 to 512 with denoising; set clamp indirect to about 10 to stop fireflies.
8. Liquid: mesh from `particles.batch` through a surfacing step, shade as glass with IOR 1.33 and absorption for colour. Gel: transmission 0.6 to 0.9, subsurface 0.2 to 0.4, roughness 0.05 to 0.15.
9. Liquid chrome: metallic 1, roughness 0.02 to 0.08, a simple environment of three or four large bright cards on black; animate the mesh with a displaced noise or metaballs.

### EEVEE route (GPU machines, being built)

Glass interface panels and chrome are often made in EEVEE; hero glass with dispersion and caustics stays in Cycles. Names below are confirmed in Blender's source.
- Engine: `scene.render.engine = 'BLENDER_EEVEE'`; `scene.eevee.use_raytracing = True`, `ray_tracing_method = 'SCREEN'`; `taa_render_samples` 64.
- On each glass material: `use_raytrace_refraction = True`, `surface_render_method = 'DITHERED'` (the blended method cannot refract), and `thickness_mode` set for the shape; Transmission Weight 1 and IOR as in the Cycles route.
- Limits: screen-space refraction shows only what is on screen and gives one layer of refraction; no dispersion and no caustics (fake the caustic patch with a texture). Glass behind glass needs Cycles.
- Glow comes from the compositor's Glare node; EEVEE has no Bloom setting.
- Engine differences: shadow caustics and the dispersion inputs need Cycles; Shader-to-RGB edge tricks need EEVEE.

### In a page

Layer order for one panel, back to front:
1. Background, kept as its own element so it can be sampled.
2. Backdrop blur: `backdrop-filter: blur(8px to 24px) saturate(140% to 180%)`. Check that the capture browser draws it; if it does not, blur a copy of the background clipped to the panel.
3. Refraction: an SVG filter with `feDisplacementMap` fed by a displacement image that is neutral grey in the middle and ramps to red and green at the edges. Scale 60 to 120 pixels for a strong lens (a tutorial used about 110).
4. Inner edge shade: an inset shadow, blur about 15 px, blended multiply at 20 to 30 percent.
5. Rim: a 1 px inner border as a linear gradient from white at 70 percent opacity to white at 10 percent, angled with the light.
6. Fill: white at 5 to 12 percent.
7. Drop shadow straight down: opacity 30 percent, offset 30 px, blur 80 px.
Merging droplets: draw the shapes in one SVG group and apply the "gooey" filter (Gaussian blur of 10 to 14, then a colour matrix that multiplies alpha by about 20 and subtracts about 8), or compute a smooth-minimum of signed distances in a canvas shader.

### In a shader

1. Describe the shapes as signed distance functions; join with a smooth minimum, k = 0.05 to 0.2 of the frame height.
2. Turn distance into a height: a rounded profile that is flat inside and falls off over the outer 10 to 20 percent.
3. Take the gradient of that height as a normal. Offset the background lookup by normal times a strength of 0.03 to 0.1 of the frame.
4. Sample red, green and blue with strengths that differ by 2 to 6 percent for the edge colour split.
5. Add a specular term from one light direction with a high exponent (60 to 200), and a Fresnel rim: (1 - n.z) raised to the power 3 to 5.
6. Frosted: average 8 to 16 background samples in a small disc.

### Grade and finish

- **View transform:** AgX; refraction and caustics need the highlight range it keeps.
- **Contrast:** High local contrast from the environment: bright strip lights against a dark or gradient ground. Blacks 0.02 to 0.04.
- **Palette and saturation:** Mostly neutral with one tint in the glass or liquid; saturation low overall (0.15 to 0.35) with small saturated accents from dispersion.
- **Texture and order:** On linear light: Glare (Bloom and a little Streaks) on speculars, dispersion in the material rather than a post chromatic aberration. Then light grain 0.1. Clean: no vignette darker than 10 %.
- **Measure:** Highlights clipped under 0.5 % of pixels; noise (fireflies) absent: 99.99th percentile not isolated single pixels; shot-to-shot white balance within Delta E 2 on a neutral patch.
- **Apply with:** `blender.render` (high samples, denoise, Glare), library HDRIs, `sandbox.run`.

### Sound

- **Palette:** Glass and water: bowed glass tones, crystal pings, wet drops, slow pours, bubbles, a shimmering pad. Music: glassy bells, celesta, FM electric piano, long airy pads, a soft sub.
- **Tempo and rhythm:** 60 to 90 bpm, slow and smooth; long crossfades between scenes.
- **Mix and effects:** Bright and wide. Long shimmer reverb (decay 3 to 5 s) on pings, a gentle chorus on pads, high shelf lift above 8 kHz, lows kept clean. Avoid harshness at 2 to 4 kHz. -16 LUFS, wide dynamics.
- **Made with:** `sound.patch` (FM bells, resonant filters for glass), `sound.design`, `music.midi` + `music.render` (Surge XT FM patches, VCSL glass and metal percussion), `mix.build` room with `rt60_s` 4.

### Operations and skills used today

`web.capture`, `web.snapshot`, `glsl.render`, `svg.render`, `blender.render`, `blender.preview`, `particles.batch`, `image.edit`; library HDRIs and shaders (3 held).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One glass sphere on a light sweep with a sharp highlight and a visible caustic, one still.",
  "style": "Glass and liquid gloss",
  "checks": [
    "one long clean highlight crosses the sphere",
    "the backdrop shows through, refracted and upside down",
    "no black fireflies or grey noise patches"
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
- `src/scene.py`: clears the startup scene, then adds a curved white backdrop, a sphere with a glass material (IOR 1.45, roughness 0), a long strip light above for the highlight and a small hard light for the caustic, and an 85 mm camera.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** `image.sheet` of the frame at full size and a crop of the highlight; `measure.visual` against the reference board.

## Motion

- Flat: 30 or 60 fps on ones. Spring easing with one overshoot of 5 to 10 percent; panels squash 3 to 6 percent on arrival. Merges take 12 to 20 frames.
- 3D: 24 or 30 fps. Move the light or rotate the object slowly (10 to 30 degrees over the shot) so highlights and caustics travel; that travel is the animation.
- Liquids: slow motion reads as expensive. Simulate at real speed and retime to 25 to 50 percent.
- Camera: locked or a slow push. Fast moves smear refraction into noise.

## Production

This style follows the `product-viz` production pipeline (lead skill `render-box-product-ad`). The stages below change in this style; the rest run as that pipeline says: `edit`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `intake` | For UI glass, reserve it for the floating control layer and keep content beneath legible. | as the base stage | `blender.check`: closed meshes, applied scale and no missing textures |
| `lookdev` | Give each glass a single relative index of refraction; reflection and transmission both follow from it. | `blender.preview`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `lighting` | Render back faces as well as front so light bends on the way in and out. | `blender.render` | `measure.grade`: Highlights clipped under 0.5 % of pixels; noise (fireflies) absent: 99.99th percentile not isolated single ... |
| `animation` | - Flat: 30 or 60 fps on ones. | as the base stage | `measure.motion`: the exported camera or pose curve file (render.motion.v1) passes its jerk and limit blockers |
| `render` | First and last frames from the First render world on `blender.preview`, judged before the whole piece is made. | `blender.preview`, `blender.render` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `sound` | Tempo and rhythm: 60 to 90 bpm, slow and smooth; long crossfades between scenes. | `sound.patch`, `sound.design`, `music.midi`, `music.render` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: AgX; refraction and caustics need the highlight range it keeps. | `measure.grade`, `measure.visual`, `blender.render`, `sandbox.run` | `measure.grade`: highlight clipping within limit (`measure.grade`) |

## Loop

**Look brief.** Glass and liquid gloss adds these lines to `src/look.md`, each with a value: flat or 3d, background, tint, clear or frosted, light shape, motion, index of refraction. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes glass and liquid gloss look right"}`; `docs_list {q: "what goes wrong with glass and liquid gloss"}`; `docs_list {q: "how do I check glass and liquid gloss is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): **Refraction present**: the difference between the background seen through the glass and the same region without the glass is large at the edge band and small in the centre; **Rim present**: a 1 to 3 pixel band along the lit edge is at least 30 percent brighter than the interior; **Text contrast**: any text on a panel keeps a contrast ratio of 4.5 to 1 against what is behind it across all frames (check the darkest and brightest background moments). Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: **Refraction present**: the difference between the background seen through the glass and the same region without the glass is large at the edge band and small in the centre · 2 the full palette, line and light on that still, check: **Rim present**: a 1 to 3 pixel band along the lit edge is at least 30 percent brighter than the interior · 3 motion at the look's own cadence (lookup), check: **Text contrast**: any text on a panel keeps a contrast ratio of 4.5 to 1 against what is behind it across all frames (check the darkest and brightest background moments) · 4 texture, grade and finish (lookup), check: **Noise**: no isolated pixels more than four times brighter than all their neighbours (fireflies); every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: letter faces in an opaque, solid colour; glass, refraction and highlights stay off the words.
Measure on the render:
- **Refraction present**: the difference between the background seen through the glass and the same region without the glass is large at the edge band and small in the centre.
- **Rim present**: a 1 to 3 pixel band along the lit edge is at least 30 percent brighter than the interior.
- **Text contrast**: any text on a panel keeps a contrast ratio of 4.5 to 1 against what is behind it across all frames (check the darkest and brightest background moments).
- **Noise**: no isolated pixels more than four times brighter than all their neighbours (fireflies).
- **No black glass**: the interior of stacked glass is not darker than 5 percent luminance unless tinted.

Common failures:
1. Glass looks grey and flat. Fix: add a detailed background and a shaped light.
2. Black patches where glass overlaps. Fix: raise transmission bounces.
3. The colour split is everywhere. Fix: scale it by distance to the edge.

## Not available yet

- splashsurf: a smooth liquid surface from `particles.batch` particles, without which liquid glass in 3D is a cloud of spheres.
- SPlisHSPlasH: one high-detail pour or splash with viscosity and surface tension, for hero liquid shots.
- Blender Mantaflow through bpy: liquid inside Blender when no particle cache exists.
- FLIP Fluids add-on: foam and spray on top of liquid (GPL, build from source).
- pmndrs postprocessing: bloom and chromatic aberration passes for Three.js pages.
- OpenVDB: volumes for mist and frosted depth.
- For the Liquid glass interface sub-look: pmndrs postprocessing.
- For the Product splash sub-look: splashsurf (pysplashsurf), SPlisHSPlasH.
- For the grade: LUT shelf; measure grade.

Not verified for this page:

- Whether `web.capture`'s software Chrome draws `backdrop-filter` and `feDisplacementMap` on a backdrop at an acceptable speed was not tested.
- Principled BSDF input names (`Transmission Weight`, `IOR`, `Subsurface Weight`, `Coat Weight`) and the shadow-caustic property names are confirmed in Blender's source. The shader now has its own dispersion inputs (`Transmission Dispersion Scale`, `Transmission Dispersion Abbe Number`), so mixing three glass shaders is only needed for an exaggerated split. What a render must settle: noise and time of shadow caustics at our sample counts.
- The displacement and shadow values come from an After Effects tutorial and were converted by eye to CSS terms.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: No glass-specific grading tutorial read. Nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From TheOrcDev/skills logo-reveal (no licence: study and cite, copy nothing).**
- A liquid-chrome logo ident made as one fragment shader, no 3D package.
- Five stages by share of length: explore 23%, breakup 23%, gather 12%, resolve 15%, lockup that holds 27%. Cue stages from the reference's structure, not its clock.
- Monochrome chrome and white on pure black; brand colour only where the mark already has it.
- Material passes may run over the official artwork (bump relief from its luminance, chrome shading), but the piece **ends on the exact official pixels**: never redraw the mark.
- Sound optional and quiet, dying before the lockup; check each stage beside the reference keyframe on one sheet.
- Ours: `glsl.render` (one pass is enough here) with the logo as a texture input, `image.sheet` for the side-by-side, `measure.visual` of the last frame against the official file as the proof of exact pixels.
- Agent loop: **define the look** (stage shares), **judge and compare** (stage sheet; final-frame equality).

## Sources

- https://www.youtube.com/watch?v=Czh7wbRtv2Y and https://www.youtube.com/watch?v=J9MORPelLZk
- https://www.reddit.com/comments/1t6avbv, https://www.reddit.com/comments/1was8df, https://www.reddit.com/comments/1y35d3w
- https://www.youtube.com/watch?v=PVSVVUChRP0 (reflection passes)
- Dispersion glass object: https://www.youtube.com/watch?v=lEPZ1IUkoB4
- Dispersion glass object: https://www.youtube.com/watch?v=_PvwU1qMk3c
- Glassmorphism: https://www.youtube.com/watch?v=ESSDAAJZjkE
- Glassmorphism: https://www.youtube.com/watch?v=dsZ7RN9ItR4
- Iridescent and holographic film: https://www.youtube.com/watch?v=dRLiO7LS2qc
- Iridescent and holographic film: https://www.youtube.com/watch?v=f17f298Zf-0
- Liquid chrome: https://www.youtube.com/watch?v=lAnUI-eTefE
- Liquid chrome: https://www.youtube.com/watch?v=V5MnJCRNISI
- Liquid glass interface: https://www.youtube.com/watch?v=J9MORPelLZk
- Liquid glass interface: https://www.youtube.com/watch?v=Czh7wbRtv2Y
- Product splash: https://www.youtube.com/watch?v=3EskeIwg2hA
- Product splash: https://www.youtube.com/watch?v=D_g1wmjo4TQ
- Grade: https://www.youtube.com/watch?v=vzbyoSbkc4Y
- Sound: https://en.wikipedia.org/wiki/Glass_harmonica
- **Practice restated from** https://github.com/TheOrcDev/skills (no licence)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Glass and liquid gloss", "liquid glass", "world.render.json"
2. **Fix the look** (write flat or 3d, background, tint, clear or frosted, light shape, motion, index of refraction to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: **Refraction present**: the difference between the background seen through the glass and the same region without the glass is large at the edge band and small in the centre · search: "glassmorphism", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Dispersion glass object", "Liquid chrome"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/object.py`, `src/pieces/studio.py`, `src/pieces/splash.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build object** on its own branch (`src/pieces/object.py`: the glass or chrome form; rendered alone with the trunk's op and params) · ops `blender.preview`, `particles.batch` · world `world_branch`, `world_change` · check: **Rim present**: a 1 to 3 pixel band along the lit edge is at least 30 percent brighter than the interior · search: "glass object"
6. **Build studio** on its own branch (`src/pieces/studio.py`: backdrop, camera and environment light; rendered alone with the trunk's op and params) · ops `blender.preview`, `particles.batch` · world `world_branch`, `world_change` · check: **Rim present**: a 1 to 3 pixel band along the lit edge is at least 30 percent brighter than the interior · search: "glass studio"
7. **Build splash** on its own branch (`src/pieces/splash.py`: drops and splash; rendered alone with the trunk's op and params) · ops `blender.preview`, `particles.batch` · world `world_branch`, `world_change` · check: **Rim present**: a 1 to 3 pixel band along the lit edge is at least 30 percent brighter than the interior · search: "glass splash"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render`, `image.edit` · world `world_change` · check: every item under Checks, legible text included · search: "Glass and liquid gloss grade", "Glass and liquid gloss sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`object` builds `src/pieces/object.py`; `studio` builds `src/pieces/studio.py`; `splash` builds `src/pieces/splash.py` · merge order: studio first (reflections need it), then object, then splash; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: IOR and roughness are trunk's `src/look.md`; a fluid cache never merges and is rebuilt (`recompute`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Dispersion glass object sub-look's values into `src/look.md`, take-b the Liquid chrome values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
