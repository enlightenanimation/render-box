---
name: sci-fi-and-hard-surface
title: Sci-fi and hard surface
description: Machined, manufactured forms (ships, mechs, robots, weapons-free props, devices, corridors) built from bevelled panels, cut lines, a few materials and small emissive accents, so the object looks designed and built.
aliases: hard surface, hard-surface modeling, hardsurface, sci fi, science fiction look, spaceship render, mech design, robot design, greebles, kitbash, panel lines, cyberpunk prop, hologram interface, hud graphics, futuristic tech, 硬表面, 科幻风格, spaceships, space ships, spacecraft, space battle, sci-fi, futuristic ships, mechs, robots, armoured vehicles, space station
not: Believable real-world materials and light with no designed machine language belong to Photoreal 3D; friendly simplified shapes belong to Stylized 3D; flat facets belong to Low poly, voxel and PS1 retro; screen breakage belongs to Glitch, CRT and Y2K screen.
---

# Sci-fi and hard surface

Machined, manufactured forms built from bevelled panels, cut lines, a few materials and small emissive accents. The viewer should believe someone engineered the object: every detail sits where a function would put it, and large calm surfaces make the detailed places count.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Clean spacecraft and near-future hardware.** White or light grey painted panels, gold or black secondary, panel gaps 1 to 2 mm, small printed labels, hard sun plus dark fill. Differs by: roughness 0.35 to 0.5 on paint, almost no wear, one sun at 5 to 8 times the fill, black or planet backdrop. Route: Cycles (`blender.render`, 256 samples); EEVEE works with ray tracing on. Tell it apart by: large unbroken panels and readable labels.
- **Worn military mech and armour.** Thick plates, 3 to 5 mm bevels, chipped paint on every convex edge, dust in every concave one, numbers and stripes as decals. Differs by: edge wear mask from the Bevel node or painted vertex colour, dirt from the Ambient Occlusion node, two paint colours and bare steel, overcast key. Route: Cycles (the Bevel node wear mask needs it); EEVEE with wear baked or painted. Tell it apart by: wear follows edges and gravity, never an even noise.
- **Cyberpunk prop and street tech.** Dense small parts, cables, stickers, exposed fasteners, two neon accent hues against dark plastic and brushed metal. Differs by: 60 percent of the surface detailed (the page default is 30), emission strength 10 to 30 on thin strips, wet ground for reflections, 35 mm lens close. Route: Cycles or EEVEE; glow from the compositor Glare node on both. Tell it apart by: the accents light the object and the ground.
- **Hologram and interface read-out.** Thin cyan or amber lines, rings, grids and numbers, flat on screen or projected in space with scan lines and 2 to 4 percent flicker. Differs by: emission only, no surface shading; line width 1 to 2 px at delivery size; additive over the plate; a wireframe pass of the subject as the centrepiece. Route: in a page (`web.capture`, SVG and canvas) or a shader (`glsl.render`); in 3D, the Wireframe node into Emission with a transparent mix. Tell it apart by: nothing is solid and every element moves on a grid.
- **Megastructure and greeble field.** Repeating modules at three sizes across a huge surface, haze for scale, tiny lights, a small ship or figure for comparison. Differs by: detail made by instancing a kit of 8 to 20 parts on faces with Geometry Nodes, fog density set so the far end loses 60 to 80 percent contrast, lens 24 to 35 mm. Route: Cycles with a volume, or EEVEE with its volumetrics for speed. Tell it apart by: scale reads from the repetition and the haze.
- **Industrial robot and product-grade machine.** Factory arm, drone or appliance finish: two-tone powder coat, rubber joints, cast and machined metal, studio light. Differs by: bevels 0.5 to 1 mm, seam lines where moulded parts meet, exact fastener patterns, three-light studio or soft box sweep. Route: Cycles at 256 to 512 samples; EEVEE for turnarounds. Tell it apart by: it could be a catalogue photograph.
- **Cassette futurism.** Beige and off-white plastic, chunky keys, ribbed vents, small amber or green displays, orange and brown accent stripes. Differs by: roughness 0.5 to 0.6 plastic with slight yellowing, radius 3 to 6 mm on every corner, stencil type decals, warm practical lights. Route: Cycles or EEVEE. Tell it apart by: nothing is touch-screen and everything has a button.

## What makes it read

1. Detail is distributed as large, medium and small, about 70, 25 and 5 percent of the visible surface. Shrink the frame to 160 px: the large forms alone must still describe the object.
2. Every edge catches light. No edge is left perfectly sharp: bevel width is 0.5 to 2 percent of the part's size, with 2 or 3 segments.
3. Panel lines follow the form: they run parallel to a silhouette edge or a main axis, 1 to 3 mm wide at real scale, and end at another line or an edge, never in the middle of a panel.
4. Details sit where a function would put them (vents near heat, hinges at openings, handles at reach), in clusters, with rest areas between clusters.
5. Two or three materials, each with a clear job: a main painted surface, a secondary bare or dark metal, a soft material at joints. Roughness varies within each by at least 0.1.
6. Emissive accents cover under 2 percent of the frame, in one hue (two for the cyberpunk sub-look), and each sits on a thing that would plausibly light up.
7. Decals (numbers, stripes, small labels) align to panel edges and take under 5 percent of the surface.
8. Shading is clean: no dark smears around cut-outs, no faceting on curved panels.

## Define the look first

- **Subject and scale**: what the machine is and its real size in metres. Default: a prop of 0.3 to 2 m, modelled at real scale.
- **Design language**: boxy, rounded or faceted; and the sub-look. Default: boxy with chamfered corners, clean spacecraft.
- **Materials**: main, secondary, joint. Default: light grey paint (roughness 0.4), dark anodised metal (metallic 1, roughness 0.35), black rubber (roughness 0.8).
- **Wear**: none, light or heavy. Default: light, on convex edges only.
- **Accent**: hue and where. Default: one cyan or orange hue, strength 5 to 15, on two or three small parts.
- **Decals**: which and how many. Default: one number, one stripe set, three small labels.
- **Light**: default one hard key at 45 degrees with a rim from behind, dark fill at a fifth of the key.
- **Camera**: default 50 to 85 mm for props, 24 to 35 mm for vehicles and interiors, slightly below eye level to add weight.

## Build it

### Cycles route

Works today on CPU and GPU machines through `blender.preview` (drafts) and `blender.render` (finals), with the scene written as a script.

1. **Block out** the large forms from primitives at real scale. Judge the silhouette before any detail.
2. **Cut and join** with Boolean modifiers (`solver = 'EXACT'` for reliability; `'MANIFOLD'` is faster on closed meshes). Keep cutters as hidden objects in a collection so the cut can be changed.
3. **Bevel** with a Bevel modifier after the booleans: `limit_method = 'ANGLE'`, `segments` 2 or 3, `harden_normals = True`. Follow it with a Weighted Normal modifier (`keep_sharp = True`) so flat panels stay flat and shade cleanly.
4. **Panel lines**: either real grooves (inset a face loop and push it in 1 to 3 mm before the bevel) or a line texture driving a bump and a darker roughness. Real grooves hold up in close shots; texture lines are enough past mid distance.
5. **Small parts**: instance a kit (bolts, vents, hatches, pipes) on chosen faces with Geometry Nodes or by script; keep a seed in the source so the layout is reproducible.
6. **Edge wear and dirt**: the Bevel node (`ShaderNodeBevel`) compared with the true normal gives an edge mask for worn paint; the Ambient Occlusion node (`ShaderNodeAmbientOcclusion`) gives a cavity mask for dust. Break both with a noise texture so wear is uneven.
7. **Accents**: Emission on small faces, strength 5 to 30. Glow comes from the compositor Glare node (`CompositorNodeGlare`), not from raising the strength.
8. **Decals**: image planes shrink-wrapped 0.2 mm above the surface, or a second UV map mixed into the base colour. Text for labels is rendered as SVG to PNG with `svg.render`.
9. Render at 128 to 256 samples with denoising; metals need an environment to reflect, so use a studio HDRI or large area lights even on a black backdrop.

### EEVEE route (GPU machines, being built)

Blender 5.3 EEVEE renders this look quickly and well when the bevels are real geometry.

- Turn ray tracing on (`scene.eevee.use_raytracing = True`) for metal reflections; `scene.eevee.taa_render_samples` 64 for finals.
- Lights: `use_shadow_jitter = True` on each key light for soft shadows.
- **Needs Cycles**: the Bevel node (rounded edges and the edge-wear mask made from it). On EEVEE use modifier bevels and bake or paint the wear mask as vertex colour.
- **Works on both**: the Ambient Occlusion node, the Wireframe node (`ShaderNodeWireframe`) for hologram lines, emission, and the compositor Glare node. EEVEE has no bloom setting of its own in this version; glow is the Glare node on either engine.
- Volumetric haze for megastructures is much cheaper here than in Cycles.

### In a page or shader

The hologram and interface sub-look needs no 3D. Build rings, grids, tick marks and numbers in SVG or canvas and capture with `web.capture`; or draw them in a fragment shader with `glsl.render`. Keep every element on a pixel grid, animate values as counters, add scan lines at 2 to 4 px pitch and a brightness flicker of 2 to 4 percent. Composite additively over the plate in a second call.

### On footage

Render the machine with a shadow catcher and matching light, then composite over the plate. Match the plate's lens, grain and black level before judging the model; a clean render over a noisy plate reads as pasted.

### Notes that hold on every route

- Detail everywhere is the commonest fault. Decide the rest areas first and protect them.
- Model at real scale: bevel widths, panel gaps and depth of field only look right when units are true.
- Booleans before bevels, bevels before weighted normals: another order gives shading smears around cut-outs.
- Keep cutters, kits and seeds in the source so a detail pass can be redone or branched.
- Two bevels do two jobs: a wide design bevel (8 to 12 segments, `limit_method = 'WEIGHT'`) on chosen silhouette edges before the cuts, and a micro bevel (angle limit 30 degrees, 3 segments for renders, `harden_normals`) after every cut.
- Micro bevel width by real size: about 3 mm on a body the size of a small robot, 1 mm on small parts; with no size known, 0.5 percent of the largest dimension. An automatic 1 percent is too much for thin parts.
- Every wall, step, groove and rounding facet must be wider than twice the micro bevel width. With `use_clamp_overlap` on, one feature that is too narrow shrinks the bevel on the whole object, far from the fault.
- If hardened or weighted normals change nothing on a panel, the face is not flat: flatten it.
- Judge shading on a glossy clay material with a close crop of every cut; a whole-object sheet hides smears and shrunken bevels.

### Grade and finish

- **View transform:** AgX or Filmic; emissive accents clip to white with a coloured halo, which is wanted.
- **Contrast:** High. Blacks close to zero for space scenes, lifted to 3 to 5 percent in hazy interiors.
- **Palette and saturation:** Neutral or cool body, one saturated accent. Teal shadows with warm practicals for the cyberpunk sub-look.
- **Texture and order:** Glare (bloom) on highlights above 1.0, slight chromatic fringe at frame edges only, fine grain 2 to 3 percent, vignette 10 to 15 percent, in that order.
- **Measure:** accent hue covers under 2 percent of pixels; glow radius under 3 percent of frame width.
- **Apply with:** the Blender compositor in the same `blender.render` call, or `glsl.render` over the finished frames.

### Sound

- **Palette:** Machines with weight: servo whines that rise and fall with joint speed, relay clicks, hydraulic hiss, low engine hum with a slow beat, metal resonance on contact, short interface beeps for read-outs. Music: low drones, pulsing synth bass, sparse percussion.
- **Tempo and rhythm:** 80 to 110 bpm or free time. Mechanical sounds are synchronised to the motion they belong to, within one frame.
- **Mix and effects:** Sub bass under 60 Hz for mass, kept mono. Interface sounds short (under 150 ms) and high (2 to 6 kHz). -14 LUFS for social delivery.
- **Made with:** `sound.patch` (servo and hum as synthesis patches), `sound.design` (hiss, impacts), `music.midi` and `music.render` for the bed, `mix.build`.

### Operations and skills used today

`blender.preview`, `blender.render`, `blender.check`, `svg.render`, `web.capture`, `glsl.render`, `sandbox.run`, `measure.visual`, `image.sheet`, `video.frames`.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One bevelled panel block with two cuts and one emissive strip, on a clay material, one still.",
  "style": "Sci-fi and hard surface",
  "checks": [
    "every visible edge shows a highlight",
    "no shading smear around either cut",
    "accent pixels are under 2 percent of the frame"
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
- `src/scene.py`: clears the startup scene, then builds a box at real size (0.4 m), cuts a vent and a hatch with Boolean modifiers (`EXACT`), adds a Bevel modifier (angle limit, 3 segments, hardened normals) and a Weighted Normal modifier, a glossy grey material, one small emissive strip, one hard key and a rim.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** `image.sheet` with a close crop of each cut; accent share in `sandbox.run`.

## Motion

- Machines move in straight lines and constant-radius arcs, one axis at a time, with a short ease in and out (2 to 4 frames) and a small settle at the end.
- Heavy parts start slowly and stop with a 1 to 2 frame overshoot; light parts snap.
- Panels and hatches open in sequence, each starting 2 to 4 frames after the last.
- Camera: slow orbit of 15 to 30 degrees, a push along the hull, or a locked beauty shot. 24 fps on ones.
- Interface elements tick in steps: values change every 2 to 3 frames, never smoothly.

## Production

This style follows the `animated-3d-film` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `bible`, `storyboard`, `animatic`, `layout`, `edit`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | **Subject and scale**: what the machine is and its real size in metres. Default: a prop of 0.3 to 2 m, modelled at real scale. | `blender.preview`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `assets` | Block out the model before adding detail. | `model.preview` | `model.preview`: `model.preview` turntable shows no shading seams on the bevels |
| `animation` | - Machines move in straight lines and constant-radius arcs, one axis at a time, with a short ease in and out (2 to 4 frames) and a small settle at the end. | as the base stage | `measure.motion`: the exported camera or pose curve file (render.motion.v1) passes its jerk and limit blockers |
| `lighting` | Light with three points (key, fill, rim) or a simple HDRI setup. | `blender.render` | `measure.grade`: accent hue covers under 2 percent of pixels; glow radius under 3 percent of frame width. |
| `compositing` | First and last frames from the First render world on `blender.preview`, judged before the whole piece is made. | `blender.preview`, `blender.check`, `blender.render`, `video.grade` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `sound` | Tempo and rhythm: 80 to 110 bpm or free time. Mechanical sounds are synchronised to the motion they belong to, within one frame. | `sound.patch`, `sound.design`, `music.midi`, `music.render` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: AgX or Filmic; emissive accents clip to white with a coloured halo, which is wanted. | `blender.check`, `measure.grade`, `blender.render`, `glsl.render` | `blender.check`: `blender.check` reports no non-manifold or zero-area faces |

## Loop

**Look brief.** Sci-fi and hard surface adds these lines to `src/look.md`, each with a value: subject and scale, design language and sub-look, materials, wear, accent, decals, light, camera. The defaults are under Define the look first; keep a default only when the request does not contradict it.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes sci-fi and hard surface look right"}`; `docs_list {q: "what goes wrong with sci-fi and hard surface"}`; `docs_list {q: "how do I check sci-fi and hard surface is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): shrink the frame to 160 px wide and confirm the large forms alone describe the object; count accent-hue pixels in `sandbox.run`, under 2 percent of the frame; compare a frame with the reference board using `measure.visual`; look along every cut-out for shading smears on an `image.sheet` of close crops. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 grey block-out of the large forms at real scale, check: the silhouette reads at 160 px · 2 cuts, bevels and weighted normals on a clay material, check: every edge shows a highlight and no cut-out has a shading smear · 3 medium and small parts with the rest areas kept (lookup), check: detailed surface is 25 to 35 percent of the visible area, or the sub-look's figure · 4 materials, wear, decals and accents, check: accent hue under 2 percent of the frame and decals aligned to panel edges · 5 motion, glow and grade (lookup), check: every earlier check still passes. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: emissive or pale letters against the dark hull, never metal on metal.
Measure on the render:
- **Silhouette**: a flat black override render at 160 px still reads as the subject.
- **Edge highlights**: on a clay render with one hard light, every visible convex edge shows a thin bright line.
- **Accent share**: pixels within the accent hue range are under 2 percent of the frame.
- **Detail share**: a high-pass of the clay render, thresholded, covers 25 to 35 percent of the object (60 for the cyberpunk sub-look).
- **Reference match**: `measure.visual` against the reference board.

Common failures:
1. Detail spread evenly over everything. Fix: delete detail from the largest panels until the rest areas return.
2. Dark smears around boolean cuts. Fix: Weighted Normal after Bevel, or add a supporting edge loop around the cut.
3. Razor-sharp edges that look like a 1990s render. Fix: bevel every edge, even at 0.5 mm.
7. A cut disappears or leaves slivers. Fix: push the cutter clearly through the surface, avoid faces that only touch, use the `EXACT` solver; `FLOAT` fails on coplanar faces and `MANIFOLD` needs closed meshes.
8. A bevel vanishes near a notch. Fix: find the shortest neighbouring edge; move the cut or reduce the radius.
9. Round edges look faceted. Fix: for a radius of r pixels at delivery size, the error of n segments is r times (1 minus cos(pi/n)); raise n until it is under half a pixel.
4. Panel lines that wander or stop in the middle of a surface. Fix: run each to an edge or another line.
5. Emission raised until the part turns white with no glow. Fix: lower the strength and add Glare.
6. Wear as even noise. Fix: mask wear to edges and dirt to cavities.

## Not available yet

- A packaged hard-surface kit (a library of bolts, vents, hatches and cutters with a placement script) is not in the product; write the kit in the scene script for now.
- No Blender extension for boolean workflows or decals is in the worker image, and none was tried in background mode.
- A measured check for panel-line direction and for bevel presence does not exist; both are judged by eye on a clay render.

Not verified for this page:

- Nothing was rendered. The settings are starting values from general practice.
- Blender names on this page (`harden_normals`, `limit_method`, `keep_sharp`, the `EXACT` and `MANIFOLD` solvers, `ShaderNodeBevel`, `ShaderNodeAmbientOcclusion`, `ShaderNodeWireframe`, `CompositorNodeGlare`, `use_raytracing`, `taa_render_samples`, `use_shadow_jitter`) were found in Blender 5.3.0's source; their behaviour was not run.
- The public skills under Practice were read as text; none of their code or helper scripts was run. The per-edge bevel weight attribute name they give was not found in the 5.3.0 definitions and is left out.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From scenario-labs/skills: scenario-blender-hard-surface (MIT).**
- **What it teaches**: hard surface is controlled light on edges. Cut first, bevel after, normals last; two bevels with two jobs; every feature wider than twice the micro bevel; the `EXACT` solver, and a broken cut means a broken cutter (open or unscaled); choose booleans with n-gons for planar machined parts and a quad cage with subdivision for continuous curves; sharpen subdivided edges with support loops, not creases.
- **Agent loop**: judge (a gate after every cut: glossy close-up, shading check) and add complexity (blockout, base stack, cuts, design pass, shading pass, export copy).
- **Does not transfer**: its helper script and its hosted tools; the gates are done here with `blender.preview` close-ups and `blender.check`.

**From EL4CTEO/blender-skills: blender-hardsurface-modeling (MIT).**
- **What it teaches**: pick the construction by destination (real-time with broad planes: live booleans, bevels and weighted normals; tight triangle budget with close detail: high and low meshes and a bake; curved product in close-up: subdivision with support loops). A symptom table for vanished cuts, vanished bevels, gradients on flat panels, pinching and faceted rounds, and the segment-count error formula.
- **Agent loop**: define the look (front, side and three-quarter shapes at the viewing distance, one known dimension) and judge (wire overlay for thin triangles, a broad moving reflection).
- **Does not transfer**: its command-line stack tool.

**From arjun988/blender-skills: hard-surface, sci-fi-punk-worlds (MIT).**
- **What they teach**: surface hierarchy (primary, secondary, tertiary, micro) with one bevel width per tier (primary edges 5 to 20 mm at 2 to 3 segments, panel lines 1 to 3 mm, micro detail 0.5 to 1 mm); panel lines placed at structural boundaries, access hatches, material changes and manufacturing seams; a table from real feature to model (sheet-metal bend: bevel and slight inset; weld: thin raised strip; bolt pattern: instanced cylinders; vent: cut plus array; cable: curve with a profile; gasket: separate mesh in a channel); small parts always instanced. Choose one lane (hard sci-fi, cyberpunk, dieselpunk and so on) and do not mix them.
- **Agent loop**: define the look (lane and hierarchy first) and add complexity (tier by tier).
- **Does not transfer**: naming rules for a game pipeline; its live-session tool calls.

**From Master0fFate/just-my-skills: cassette-retrofuturism (MIT).**
- **What it teaches**: for the cassette futurism sub-look on screens: light that looks emitted (one phosphor colour on black), tall condensed display type, horizontal signal bars, illuminated frames, and three strengths (strong on the main display, moderate on secondary panels, none on data and controls, which stay sharp).
- **Agent loop**: define the look and judge (review the rendered output; a code check cannot establish a visual match).
- **Does not transfer**: application retrofit steps.

## Sources

- **Practice restated from** https://github.com/scenario-labs/skills (MIT)
- **Practice restated from** https://github.com/EL4CTEO/blender-skills (MIT)
- **Practice restated from** https://github.com/arjun988/blender-skills (MIT)
- **Practice restated from** https://github.com/Master0fFate/just-my-skills (MIT)
- Read and not used (a generative pipeline, not a drawn look): https://github.com/TheMarco/Scenario-Selfie-Hologram
- Interface and hologram examples: https://www.youtube.com/watch?v=d2sS4AKdwmI , https://www.youtube.com/watch?v=wc7JZn_wEPg , https://www.youtube.com/watch?v=pnRRmlmZ6Z0
- Blender source, version 5.3.0, for the property and node names: https://projects.blender.org/blender/blender

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Sci-fi and hard surface", "hard surface", "world.render.json"
2. **Fix the look** (write subject and scale, design language, materials, wear, accent, decals, light to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: **Silhouette**: a flat black override render at 160 px still reads as the subject · search: "hard-surface modeling", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Clean spacecraft and near-future hardware", "Worn military mech and armour"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/hull.py`, `src/pieces/greebles.py`, `src/pieces/light.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build hull** on its own branch (`src/pieces/hull.py`: the main forms; rendered alone with the trunk's op and params) · ops `blender.preview` · world `world_branch`, `world_change` · check: **Edge highlights**: on a clay render with one hard light, every visible convex edge shows a thin bright line · search: "sci-fi hull"
6. **Build greebles** on its own branch (`src/pieces/greebles.py`: panels and greebles; rendered alone with the trunk's op and params) · ops `blender.preview` · world `world_branch`, `world_change` · check: **Edge highlights**: on a clay render with one hard light, every visible convex edge shows a thin bright line · search: "sci-fi greebles"
7. **Build light** on its own branch (`src/pieces/light.py`: lights, camera and set; rendered alone with the trunk's op and params) · ops `blender.preview` · world `world_branch`, `world_change` · check: **Edge highlights**: on a clay render with one hard light, every visible convex edge shows a thin bright line · search: "sci-fi light"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render`, `blender.check`, `measure.visual` · world `world_change` · check: every item under Checks, legible text included · search: "Sci-fi and hard surface grade", "Sci-fi and hard surface sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`hull` builds `src/pieces/hull.py`; `greebles` builds `src/pieces/greebles.py`; `light` builds `src/pieces/light.py` · merge order: hull, then greebles, then light; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: scale and the bevel width are trunk's `src/look.md`; the `.blend` is rebuilt (`recompute`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Clean spacecraft and near-future hardware sub-look's values into `src/look.md`, take-b the Worn military mech and armour values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
