---
name: render-box-museum-object-study
description: Study one object as a museum would show it - a slow turntable, raking light that reveals surface, close details with captions, a scale bar and provenance - from a scan, a photo set or a model, as stills and a short film. Use it for "a turntable of this scanned fossil", "the coin obverse and reverse with raking light", "an exhibit film of the statue from every side", "a conservation record of the vase". Not for a product sold by its looks, a game prop, or a character showcase.
---

# Museum object study

One object studied as a museum would show it: a slow turntable, raking light that reveals surface, close details with captions, scale and provenance, from a scan, a photo set or a model, as stills and a short film. Send an object sold as a product to `render-box-product-ad`, a game-ready asset to `render-box-3d-game-ready-model-and-prop`, a character turnaround to `render-box-character-showcase-and-turnaround`, and a scanned place to `render-box-environment-and-diorama`.

## What done looks like

- Stills: front, back, sides and two details, 3000x3000 PNG, on neutral grey with a scale bar.
- A turntable of 12 to 24 seconds at 1920x1080, one full turn, constant speed, loop-clean.
- One raking-light detail that shows surface relief.
- Colour true to the reference (a colour chart in the scan when available) and scale stated.
- A caption card: name, date, material, size, collection or source.

## Define the look first

1. **The object and its record:** name, date, material, dimensions, source; never invent provenance.
2. **The source:** scan mesh, photo set for `splat.train` or `real2sim.reconstruct`, or a supplied model.
3. **The light:** soft key for record shots, one raking light for relief.
4. **The details:** two or three regions worth a close look, with words for each.
5. **The style:** Photoreal 3D or Splat for records; Pen-and-ink for catalogue plates; Limited palette for gallery drama.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked: goal: a 12-second turntable on grey with a scale bar · look: soft key and fill, a raking pass for relief, constant turn · fixed: the scan or model as supplied, its colour and size · checks: `media.probe` size and count; `measure.visual` first frame against last: same, min_ssim 0.95 (a clean loop); a middle frame against the first: changed · judge at: frames 1, 144 and 288 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-museum-object-study`; the style file; `render-box-real-to-sim-reconstruction-and-scene-capture` (for `real2sim.reconstruct`); `render-box-blender`; `render-box-vision-measure`. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with museum object study"}`; `docs_list {q: "what number passes for museum object study"}`; `docs_list {q: "what should I do first on museum object study"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/turntable.bpy.py` · `src/record.json` (name, date, material, size, source). Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.render {script: "src/turntable.bpy.py", frame_start: 1, frame_end: 288}`. To change a take, edit the source and save a new version, never new arguments.
**Judge.** `media.probe` size and count; `measure.visual` first against last frame: same (loop); a middle frame against the first: changed; the scale bar length against the record size. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 the object on grey with one camera, check: scale bar matches the record · 2 the turntable, check: first and last frames match · 3 raking light pass (lookup), check: relief reads at 540 px · 4 detail shots with captions (lookup), check: every caption is from the record · 5 caption card and sound, check: no invented fact. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: one real object in true colour and light. Not for a generator, which invents surface.

## Steps

1. **Record.** Write `src/record.json` from the source; ask for what is missing, never guess dates or places.
2. **Geometry.** Clean the scan (holes, floaters), keep its colour; or `splat.train` from the photo set.
3. **Scale.** Set real size from the record; add a scale bar.
4. **Light.** Soft record light, then a raking light at 10 to 20 degrees.
5. **Turntable.** One full turn, constant speed, loop-clean.
6. **Details.** Two close cameras with captions.
7. **Deliver.** `typst.compile` caption card, `ffmpeg.run`, `media.verify`.

A worked source-only world for the smallest version is in `examples/common/grid/museum-object-study/`.

## Add complexity in this order

1. One still on grey.
2. Turntable.
3. Raking light.
4. Detail shots.
5. Captions and a card.
6. A catalogue plate in line.

## Sub-kinds

- **Catalogue plate:** front and back stills with a scale bar.
- **Turntable record:** one turn, neutral light.
- **Relief study:** raking light swept across the surface.
- **Exhibit film:** turntable, details and captions with a soft narrator.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | True materials and light, as if photographed; the object at true scale and colour under stated light. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | core | Ink contours with hatching from tone; the object at true scale and colour under stated light. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | core | Two or three colours and hard shadow; the object at true scale and colour under stated light. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | core | A scanned real place or object; the object at true scale and colour under stated light. | nothing |
| Stylized 3D (`stylized-3d`) | works | Simplified forms and a planned palette; the object at true scale and colour under stated light. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | An orthographic miniature on a base; the object at true scale and colour under stated light. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Soft washes over a clay render; the object at true scale and colour under stated light. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | A quick drawn line that boils; the object at true scale and colour under stated light. | nothing |
| Flat vector (`flat-vector`) | works | Flat shapes, exact labels; the object at true scale and colour under stated light. | nothing |
| Motion graphics (`motion-graphics`) | works | Labels, arrows and values that build; the object at true scale and colour under stated light. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Words carry the piece; the object at true scale and colour under stated light. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Glass and gloss surfaces; the object at true scale and colour under stated light. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Two tones and a dot pattern; the object at true scale and colour under stated light. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Single-stroke lines a plotter could draw; the object at true scale and colour under stated light. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | A film or archive print; the object at true scale and colour under stated light. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Rendered elements set into filmed plates; the object at true scale and colour under stated light. | nothing |
| Toon and cel (`toon-and-cel`) | rare | Flat tones with drawn outlines; the object at true scale and colour under stated light. | nothing |
| Anime (`anime`) | rare | Cel shading with painted light; the object at true scale and colour under stated light. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Faceted or voxel forms; the object at true scale and colour under stated light. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Painted surfaces over the true forms; the object at true scale and colour under stated light. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Card or clay pieces on held frames; the object at true scale and colour under stated light. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Pure form and motion; the object at true scale and colour under stated light. | nothing |
| Pixel art (`pixel-art`) | rare | A small grid and a fixed palette; the object at true scale and colour under stated light. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | rare | Panelled hard-surface forms; the object at true scale and colour under stated light. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | A broadcast tape look; the object at true scale and colour under stated light. | nothing |

No fit: 2D cut-out and rigged puppet, Shader and generative, Glitch, CRT and Y2K screen.

## Sound

Silence or a quiet room tone; a soft narrator for exhibits.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Loop | `measure.visual` first against last | same, min_ssim 0.95 |
| Scale | scale bar against the record | within 1 percent |
| Facts | captions against `src/record.json` | nothing not in the record |
| Files | `media.verify` | decode, size, length |

## Not available yet

- Colour calibration from a chart in the photo set; match by eye to a reference photo.

## Turntable page (model-viewer)

For a quick museum turntable of one GLB, load `vendor/model-viewer.min.js` as a module in a `web.capture` page, set `src` to the GLB input, `interaction-prompt="none"`, no `auto-rotate`, and set `camera-orbit` from the seek time (`${360*t/duration}deg 75deg auto`) after the `load` event; the model should fill the frame and turn exactly once. For lit, ray-traced study shots use `blender.render`. Source: https://github.com/google/model-viewer (Apache-2.0).
## Path-traced light in a page (three-gpu-pathtracer)
For soft studio light, contact shadows, glass and true reflections on a three.js scene in a page (an object study, a
product on white, a web piece that must look photographed), use the image's three-gpu-pathtracer 0.0.24 (MIT) instead
of tuning shadow maps: map `{"imports": {"three": "./vendor/spark/three.module.min.js", "three-mesh-bvh":
"./vendor/pathtracer/three-mesh-bvh.module.js", "three/examples/jsm/postprocessing/Pass.js":
"./vendor/pathtracer/Pass.js", "three-gpu-pathtracer": "./vendor/pathtracer/three-gpu-pathtracer.module.js"}}`,
make a `WebGLPathTracer(renderer)`, set `renderDelay = 0`, `fadeDuration = 0`, `minSamples = 0`, `tiles.set(1, 1)` and
`stableNoise = true`, seed `Math.random` before it is built, call `setScene(scene, camera)`, and in the seek handler
call `renderSample()` until `samples` reaches the frame's count (32 to 256) before the frame is taken; after a camera or
object move call `updateCamera()` or `setScene` again. Check: noise (the spread of a flat patch of the white ground)
falls as samples rise, and two captures with the same seed give identical frames. Pitfalls: the defaults wait on the
wall clock (`renderDelay`, `fadeDuration`), so a capture without the settings above catches the raster preview; the
worker's GPU is a CPU (SwiftShader), so keep pages small (under about 1280 px) and samples modest, and leave a film to
`blender.render` (Cycles). Best for one path-traced still or a short page on CPU. Not for a long film or heavy
geometry: use `blender.render`.
