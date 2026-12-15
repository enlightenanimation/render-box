---
name: render-box-character-showcase-and-turnaround
description: Present one character - a looping turntable, beauty stills, clay and wireframe passes, a model sheet, a pose sheet and an expression sheet - from a supplied model, a built figure or a 2D puppet. Use it for "show my character on a turntable", "make a model sheet with front, side and back", "render a portrait of this sculpt", "rig test with stress poses", "present this creature for my portfolio". Not for a character acting in a story, a walk or attack cycle, a game prop or a sprite sheet.
---

# Character showcase and turnaround

Use it when someone wants a character presented: a turntable, beauty shots, a model sheet, or a rig test with stress poses and expressions. Send a character acting in a story to `render-box-scene-with-people` or `render-box-short-film`, a looping walk or attack to `render-box-rigged-character-and-motion-cycle`, a prop for a game to `render-box-3d-game-ready-model-and-prop`, and a 2D sprite sheet to `render-box-2d-sprite-tileset-and-ui-kit`.

A real person's turnaround from their own consented footage is a hosted generation, not an engine pass: Omni `r2v` with every approved photo and video together, as in [the worked 360](../render-box-generators/references.md#worked-example-a-360-turnaround-from-a-persons-own-footage).

## What done looks like

- A turntable: 6 to 10 seconds, one full 360-degree turn that loops, 24 or 30 frames a second; 1:1 or 9:16 for social, 16:9 for a portfolio page. MP4, and a transparent WebM when asked.
- Stills: full body, bust and one detail at 2000 px or more on the long side, with a clay pass and a wireframe pass of the same views when the work is 3D.
- For a rigged character: a pose sheet (6 to 8 stress and acting poses) and an expression sheet (6 to 12 faces), each tiled with `image.sheet`.
- For 2D or anime: a model sheet with front, three-quarter, side and back at the same height on guide lines.
- Checks passed: the character fills 70 to 85 percent of the frame height in every turntable frame; the frame after the last equals the first; feet rest on the ground; no mesh clips in any pose; the views of a model sheet agree in height within 1 percent.

## Define the look first

Write these down before the first render:

- **What is shown:** a finished model the person supplies (GLB, FBX, .blend), a figure to build (`human.build`), or a 2D puppet (`puppet.render`).
- **Purpose:** portfolio, client approval, model sheet for a film, or rig acceptance. It decides which deliverables matter.
- **Style:** one column of the grid. Shading and line rules come from that style's file, not from this skill.
- **Pose:** never the bare A-pose for the hero render. One standing pose, weight on one leg, a silhouette that reads as a black fill.
- **Light:** three-point by default: key 45 degrees to one side and above, fill at one third of the key, rim behind at double the key. The lights stay fixed to the world; the character turns under them.
- **Backdrop:** a neutral gradient or a curved studio floor whose value contrasts the character's main value.
- **Camera:** 70 to 85 mm for the full body, 100 mm for the bust, at chest height.
- **From the person:** the model or reference art, the name, and which views or expressions matter.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Stylized 3D: goal: A stylized fox adventurer on a looping turntable with a pose sheet · look: complementary backdrop 20 percent darker than the fur; rim light visible on the lit edge; asymmetric pose with a clear line of action; hair and tail settle within 12 frames; 48-frame loop at 24 frames per second · fixed: what the person supplied (product, logo, footage, words, data) · checks: `measure.visual`: frame after the last against the first, expect same, min_ssim 0.99; figure height 70 to 85 percent of frame height (object-ID pass from `blender.render` passes); silhouette test: black fill of four views all differ (`measure.visual` expect changed); then seen: it reads at phone size and nothing looks unfinished · judge at: frames 1, 31, 61, 91 and 120 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-character-showcase-and-turnaround`; the style file, here `docs/styles/stylized-3d.md`; `render-box-blender` (for `blender.preview`); `render-box-vision-measure` (for `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with character showcase and turnaround"}`; `docs_list {q: "what number passes for character showcase and turnaround"}`; `docs_list {q: "what should I do first on character showcase and turnaround"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/turntable.py` · `src/character.json` · `assets/character.glb`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/turntable.py", frame_start: 1, frame_end: 120, samples: 8}` as saved in the recipe; it writes frames of one full turn. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 1, 31, 61, 91 and 120: `measure.visual` of the frame after the last against frame 1, expect same, min_ssim 0.99; figure height 70 to 85 percent of the frame. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey figure, fixed camera, turn only, check: the turn closes at min_ssim 0.99; height 70 to 85 percent · 2 materials and palette, check: palette as briefed; no stretched texture at frames 31 and 91 · 3 three-point light and backdrop (lookup), check: the figure separates from the backdrop at every quarter · 4 pose and silhouette (lookup), check: black-fill silhouettes of the four views all differ · 5 detail stills and sheet (lookup), check: detail stills sharp at full size; the sheet is labelled. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **generator first**. Best for a character sheet and turnaround of an invented character: an omni model generates a 360 degree turnaround video speaking varied lines with varied expressions, and the sheet is pulled from it. Not for a game-ready model with budgets or a clay and wireframe view: use the code route (Blender turntable). Hosted route: turnaround video speaking varied lines (video from references) > views, expressions and voice sample pulled from it > voice alignment > sheet assembled as world files. Chain: [render-box-character-sheet-from-references](../render-box-character-sheet-from-references/SKILL.md).

## Steps

1. **Intake.** Run `blender.check` on the model for its facts (objects, armature, shape keys, scale, materials) and `model.preview` for a first look. If the scale or the up axis is wrong, fix it in the stage script before anything else.
2. **Stage.** Write `stage.py`, a Blender script that imports the model, puts the feet on the ground at the origin, measures the bounding box, builds the backdrop and three lights sized from the box, and sets the camera distance so the figure fills 80 percent of the height. Render one front still with `blender.preview`. If the silhouette merges with the backdrop, change the backdrop's value.
3. **Pose.** Apply `pose.json` (bone rotations) by script, or freeze one frame of a clip from `motion.match` and `motion.retarget`. Render front, three-quarter, side and back with `blender.preview` and tile them with `image.sheet`. Look for broken shoulders, clipped cloth and a weak silhouette; fix weights when the mesh collapses rather than hiding it with the pose. For a character that arrives without a rig, face shapes or a draped garment, `rig.auto`, `face.shapes_from_template` and `cloth.drape` are taught in the `render-box-blender` skill's `characters.md` (each not yet verified): look at every result on a sheet.
4. **Look.** Apply the style file's materials and line settings. Render the bust at preview quality and run the style's checks.
5. **Turntable.** `turntable.py` turns an empty at the bounding-box centre on the ground (the character's parent) through 360 degrees over N frames with linear interpolation, and renders frames 0 to N minus 1. Render with `blender.render {script, frame_start, frame_end, samples, resolution_x, resolution_y}` and join with `ffmpeg.run`. Check the seam: `measure.visual` with `candidate` the frame after the last, `reference` the first, `expect: "same"`.
6. **Stills.** Render full body, bust and detail at final samples. Clay: set the view layer's `material_override` to one grey Principled BSDF at roughness 0.7. Wireframe: a Wireframe modifier on a copy, over the clay pass.
7. **Rig test** (rigged characters). `stress.json` lists arms up, arms forward, deep squat, torso twist 60 degrees, head turn 80 degrees, fist and sit. Render each from two fixed cameras. Look for volume loss at shoulders, elbows, hips and knees; repair weights or add corrective shapes, then render the same poses again.
8. **Expressions** (rigged faces). `faces.json` gives shape-key or bone values per expression. Render the bust for each and tile with `image.sheet`. Compare each against neutral with `measure.visual {expect: "changed", min_changed}`; no difference means an empty key.
9. **Deliver.** The turntable, the stills, the sheets and a short facts file: height, triangle count, bones, shape keys.

A worked source-only world for the smallest version is in `examples/common/grid/character-showcase-and-turnaround/` (written from reading, not run).

## Add complexity in this order

1. The model on a plain backdrop, one front still that frames correctly.
2. A posed figure and four views.
3. Three-point light and the style's materials.
4. The looping turntable.
5. Beauty stills with depth of field (f/4 on the bust).
6. Clay and wireframe passes.
7. Stress poses and the expression sheet.
8. Secondary motion on the turntable: hair and cloth settle, a blink, a breath cycle of 4 seconds.
9. A name card and music for a social cut.

## Sub-kinds

- **Sculpt presentation:** no rig; keep a designed pose; the clay pass matters most.
- **Model sheet for production:** orthographic camera, four views on guide lines, flat light, colour chips. Stills only.
- **Rig acceptance:** steps 7 and 8 are the deliverable; add a GLB round trip and compare the result with `measure.mesh_match`.
- **Portrait:** bust only, 85 to 100 mm, eye highlights, an optional slow push-in.
- **Creature:** add a 1.8 m human silhouette for scale and a walk pose.
- **Game character card:** turntable plus triangle count and texture sizes; the idle belongs to `render-box-rigged-character-and-motion-cycle`.
- **2D or anime character sheet:** four views, an expression row and a mouth chart, drawn or rendered flat.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | Skin, eyes and hair carry it: three-point light, 85 mm, subsurface skin, clay and wireframe passes beside the beauty. | no hair grooming or skin detail operation; posing an unrigged sculpt needs a rig-building operation |
| Stylized 3D (`stylized-3d`) | core | The most posted kind: pushed proportions, strong pose, soft coloured light, a looping turntable with hair settle. | posing an unrigged mesh needs a rig-building operation |
| Toon and cel (`toon-and-cel`) | core | Two-tone shading must hold from every turntable angle; check the shadow shape on the face at each quarter turn. | Cycles only: toon shading by emission ramp, lines by Freestyle; not rendered yet |
| Anime (`anime`) | core | Deliver a model sheet: four aligned views, an expression row and a mouth chart, flat light, Standard colour. | no VRM import in the image; face shadow by normal transfer is untested here |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | core | Show triangle count and wireframe; flat shading, nearest-filtered textures, low render size scaled up without smoothing. | none |
| Hand-painted 3D (`hand-painted-3d`) | core | Light is painted into the texture, so use near-flat lighting and show the texture sheet beside the turntable. | texture painting is procedural or baked only; no paint operation |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | core | The showcase is a parts sheet, a pose sheet, a mouth chart and a short idle; a turn is a view swap. | no operation splits one drawing into layers; no mesh deform or springs in `puppet.render` |
| Isometric and miniature (`isometric-and-miniature`) | works | A character as a game piece on a small base: orthographic turn in eight steps rather than a smooth spin. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Best as stills: a painted portrait and three painted views. A turning model needs stroke coherence between frames. | painterly stroke look on a turning model flickers; no temporal paint filter |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | A clay maquette on a wire stand: turn in 12 to 24 stepped positions, slight wobble and fingerprint bump. | no fingerprint or clay-surface material preset |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | A sketch model sheet: line-only views with construction lines; redraw wobble every second frame for a drawn turn. | line wobble between frames is unmanaged |
| Flat vector (`flat-vector`) | works | A vector character sheet: views, colour chips and poses as SVG, plus a Lottie idle for apps. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | A figure cast in glass or chrome: thick refractive material, studio light strips, slow turn to move the highlights. | glass needs high samples; hosted render time is the limit |
| Pixel art (`pixel-art`) | works | A pixel character sheet: eight facing directions rendered from 3D and cleaned to a fixed palette. | palette control across frames is manual |
| Limited palette and noir (`limited-palette-and-noir`) | works | A portrait cut by one hard light; the palette is two or three tones, so the silhouette and rim matter most. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | works | A scanned person or statue shown by an orbit; a showcase only, since nothing in it can pose. | a scan has no rig, so no poses or expressions |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Character plates as stills, in the manner of an illustrated book; hatching density from the light value. | hatching that follows the form needs a curvature pass; not built |
| Motion graphics (`motion-graphics`) | rare | Only as an animated reveal of a mascot sheet: parts fly in, labels draw on. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | An abstract figure or mascot blob on a studio turntable; treat as a product-style reveal. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | A turntable passed through an ordered dither; keep the pattern fixed to the screen so it does not swim. | nothing |
| Shader and generative (`shader-and-generative`) | rare | A ray-marched figure built from distance functions, turned by rotating the camera ray. | no skeleton in a shader figure |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Single-weight line views of a character, ready for a pen plotter. | Freestyle SVG export in the image is unverified |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | A character select screen: low-resolution turn with scan lines and a name plate. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | A maquette filmed as if on old stock, for making-of pieces. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | A creature standing in a filmed plate as a reveal shot; belongs mostly to VFX shot on footage. | light matching to the plate is manual |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | The frame is the style; the character keeps its own. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | Show the clay pass beside the final. | nothing |

No fit: Kinetic typography.

For toon and anime looks on Cycles, shade with a fixed light vector into a constant colour ramp into Emission, and fix that vector to the camera so the shadow shape holds through the turn. For a stepped, hand-animated turn, hold each rendered frame for two or three when joining with `ffmpeg.run` instead of re-keying the spin.

## Sound

Optional light bed; a voice line if the character speaks; usually silent.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Loop seam | `measure.visual`, frame after the last against the first | `expect: "same"` |
| Each expression differs from neutral | `measure.visual` | `expect: "changed"` with `min_changed` |
| Frame fill | bounding box in the stage script | 70 to 85 percent of the height in every frame |
| Model sheet heights | bounding box per view | within 1 percent |
| Delivery file | `media.verify` | the asked size, frame rate and duration |

`measure.visual` compares frames at up to 640 px, so it proves a seam or a change, never fine detail.

## Not available yet

- Building a control rig on an unrigged mesh, or automatic skeleton and weights. Pose a sculpt only when it arrives rigged or is built with `human.build`.
- Copying a template head's expression set to a new head.
- VRM avatar import, and converting imported EEVEE toon materials to Cycles in one call (EEVEE itself is not offered on CPU machines).
- Hair grooming, skin detail and spring-driven hair or cloth settle as operations; do them in the Blender script.

Procedure in the world tree: `procedure.md` beside this page.
