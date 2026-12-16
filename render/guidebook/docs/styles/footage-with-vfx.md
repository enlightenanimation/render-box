---
name: footage-with-vfx
title: Footage with VFX
description: Filmed footage with made elements added so that both seem to have passed through the same camera at the same moment; the plate sets every value.
aliases: vfx, visual effects, compositing, cg on live action, tracked cg, green screen, set extension, sky replacement, object removal, clean plate, match move, fooh, 实拍特效, 合成特效, 视觉特效
not: A fully rendered picture with no plate belongs to Photoreal 3D; a captured scene shown as splats belongs to Splat and scanned reality.
---

# Footage with VFX

Filmed footage with made elements added so that both seem to have passed through the same camera at the same moment. The filmed plate sets every value; the added element is adjusted until it obeys them.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **CG object in a tracked shot.** Camera solved, shadow catcher under the object, light fitted from the plate, grain and lens matched; the default of this style. Also called cgi in real footage, 3d in my video, matchmove. Differs by: Solve error under 1 px and a stick test at three depths; Shadow catcher under the object; lights fitted from the plate; Grain and blur measured from the plate and applied to the element only. Route: Today: `video.camera_solve` > `real2sim.fit_light` > `blender.render` > composite; EEVEE route (GPU machines, being built): A fast preview only; final in Cycles for matching shadows. Tell it apart by: Object slides under 1 px against a plate feature; Black level of the element within 2 percent of the plate's; Contact shadow present within 3 px of the base.
- **Clean-up and removal.** Something removed, nothing added: clean plate by inpainting or patch tracking; success is zero flicker over 5 frames. Also called remove object, paint out, wire removal. Differs by: Clean plate from inpainting one frame, then tracked; Patch feather 4 to 8 px; grain re-added on the patch; Locked or solved shots only. Route: Today: `video.segment` > `image.inpaint` (per plate) > track > composite. Tell it apart by: No flicker: patch area difference frame to frame matches the surroundings; Nothing of the removed thing visible on any frame; Grain on the patch within 10 percent of the plate's.
- **Drawn effects on footage.** Flat drawn lines and shapes on twos that follow a tracked person or object; no lighting match wanted. Also called scribble animation, doodle on video, hand-drawn fx. Differs by: Lines on twos, 4 to 8 px, one or two colours; Follow tracked points with 5-frame smoothing; No light or grain match. Route: Today: point tracks from a `sandbox.run` script (no tracking operation yet), drawings as a `web.capture` layer, then composite. Tell it apart by: Drawings change every second frame; Drawings stay within 10 px of their target; Plate untouched outside the drawings.
- **Element effects.** Pre-shot or simulated flashes, smoke and sparks added with screen or add blending, plus 2 to 4 frames of interactive light on the scene. Also called muzzle flash, explosion in video, fire and smoke overlay. Differs by: Screen or add blending in linear light; Interactive light for 2 to 4 frames on nearby surfaces; Element blurred and grained to the plate. Route: Today: library clip or simulation > track > composite. Tell it apart by: Nearby surfaces brighten on flash frames; Element never clips to flat white over more than 2 percent of pixels; Element is tracked: no slide.
- **Green screen into a 3D set.** Subject keyed with spill removal, camera matched to a rendered set, soft edge 1 to 2 px, light wrap 3 to 6 px. Also called keying, virtual set, place yourself in 3d. Differs by: Key with spill removal; soft edge 1 to 2 px; light wrap 3 to 6 px; Set camera matched in height, tilt and focal length; Subject regraded to the set's key direction. Route: Today: `video.segment` or a key, a soft matte made in a script (no soft-matte operation yet), `blender.render`, then composite; EEVEE route (GPU machines, being built): Good for the set render when speed matters. Tell it apart by: No green in edge pixels: green excess under 2 percent; Feet contact shadow present; Subject and set black levels within 2 percent.
- **Oversized CG advert.** A product 10 to 100 times life size on a real street; phone-camera shake kept; strong contact shadows; 5 to 10 seconds. Also called cgi ad, fake out of home, giant product in city. Differs by: Object 10 to 100 times life size, anchored to a building or street; Keep the handheld shake; add camera-matched motion blur; Strong ambient occlusion where it meets the street; haze for distance. Route: Today: `video.camera_solve` > `blender.render` > composite; EEVEE route (GPU machines, being built): Preview only. Tell it apart by: Scale reads: object spans over 30 percent of frame height; Distant parts are hazed: contrast falls with depth; No slide against the street.
- **Set extension.** Painted or rendered scenery beyond the filmed set, joined along a soft edge with matched haze and grain; locked or solved camera. Also called extend the building, matte painting on footage, digital backlot. Differs by: Join along a soft edge hidden on a natural line; Haze and grain matched; extension slightly softer than the plate; Parallax only if the camera travels. Route: Today: `video.camera_solve` > `image.edit` or `blender.render` > composite; EEVEE route (GPU machines, being built): Fine for distant extensions. Tell it apart by: No visible seam: gradient across the join under the plate's noise level; Perspective lines of plate and extension meet within 1 degree; Extension holds still against the plate.
- **Sky replacement.** Sky matte from segmentation, new sky tracked to camera rotation only, horizon haze blend 5 to 15 percent, foreground regraded to the sky. Also called new sky, fantasy sky, day to dusk. Differs by: Sky matte feathered 2 to 4 px; new sky follows camera rotation only; Horizon haze 5 to 15 percent blend; Foreground regraded toward the sky's colour. Route: Today: `video.segment` > image or clip sky > composite > `video.grade_match`. Tell it apart by: No halo at the skyline: edge brightness between sky and ground values; Sky drifts with the pan at the right rate; Foreground colour temperature moves toward the sky's.

## What makes it read

1. **Black and white points match.** The element's darkest shadow equals the plate's darkest shadow, and its brightest highlight equals the plate's, in each of red, green and blue.
2. **Contact.** An object on a surface has a dark, tight contact shadow and, on glossy surfaces, a reflection. Without both it floats.
3. **The same lens.** The element carries the plate's distortion, defocus for its depth, motion blur for the plate's shutter, colour fringing and vignette.
4. **The same grain.** Grain is added to the element last, measured from the plate, different in each channel and stronger in shadows.
5. **Edges as soft as the plate's.** A filmed edge is one to three pixels soft; a rendered edge is sharper and must be blurred to match.
6. **It sticks.** A tracked element does not slide against the plate by more than about half a pixel.
7. **Light has one direction.** The element's key light, shadow direction and colour agree with the plate, and bright elements light their surroundings.
8. **Things in front stay in front.** People and objects that pass before the element cover it, with a matte that keeps hair and motion blur.

## Define the look first

- **Kind of shot**: one of the sub-looks. It decides the route below.
- **Plate facts**, measured before anything is made: resolution, frame rate, colour space, shutter (estimate from blur length), focal length, key light direction and colour, black and white levels, grain size.
- **Working space**: default scene-linear. Convert the plate in and the result out; light adds correctly only in linear.
- **What touches what**: surfaces the element stands on, reflects in or lights. Default: a ground plane.
- **Who passes in front**: default none; if anyone does, plan the matte.
- **How real**: invisible (default) or visibly stylised.
- **Length**: default the plate's length, 3 to 10 seconds.

## Build it

### CG object into a plate

1. Turn the plate into frames (`video.frames`) and solve the camera with `video.camera_solve`. It writes `camera.blend`, `cameras.json` and `points.ply`; it refuses plates it cannot solve (a pan with no travel, a blurred whip, nothing fixed to track). Scale is a guess: set `depth_m` from a known distance.
2. Remove lens bend from the plate using the solved k1 when it is not small, and work on the straightened plate. Re-apply the bend to the finished composite or to the element alone.
3. In Blender open `camera.blend`. Use the solved points to place a ground plane and rough proxy shapes for anything the element touches or reflects in.
4. Light: a world from a library HDRI that resembles the place, rotated to match the plate's shadow direction, plus one sun or area light as the key. `real2sim.fit_light` can fit light power to a plate frame.
5. Render passes: the element with alpha; a shadow-catcher pass on the ground; diffuse and glossy separately; the element's reflection on glossy proxies; cryptomatte or object index; depth; motion vectors. One light group per coloured light.
6. Composite in this order: plate; multiply the shadow pass; add the reflection pass where the plate's own reflection is hidden; the element over; a light wrap of 2 to 4 pixels weighted by the background brightness; edge blur to plate sharpness; defocus by depth; motion blur from vectors; lens bend, fringing, vignette on the element; grain; output transform.
7. Match levels by measuring: sample the plate's darkest and brightest neutral areas and scale the element's black and white per channel to them. `video.grade_match` gives a starting look-up table.

### Layered 2D elements

1. Elements are clips on black (or with alpha). The library holds none today, so render them: `particles.batch` or a Blender smoke bake to a flipbook, or `glsl.render` for sparks and energy.
2. Blend bright elements with add in linear (screen in display space); smoke and dust by a luminance matte.
3. Scale each element to its distance, flip and offset copies by a frame or two so no two look the same.
4. Interactive light, on flash frames only, as feathered brightened areas. Values from a muzzle-flash tutorial: at the source, brightness about +150 with reds raised and whites tinted orange about 14 percent; a wide soft area over the nearby figure at about +0.5 exposure; a faint patch on nearby objects at about +12 with a 170 pixel feather. `video.relight` adds a directional light from estimated depth.
5. Put haze behind foreground figures using a matte from `video.segment`.
6. Shared blur, grain and grade over everything.

### On footage: planar insert

See the project skill "Screen or sign replacement". In short: track the plane, test the track by stabilising, corner-pin the insert in linear light, restore or fake reflections, match defocus, lift blacks, grain.

### On footage: removal and clean plate

Mask the object with `video.segment`, grow the mask over its shadow and blur, stabilise to the background, take the per-pixel median over time where the background is ever visible, fill the rest with `image.inpaint` on one reference frame, warp back, and add grain to the patch. State the limits (near parallax, moving water or leaves, changing light) instead of delivering a smear.

### Lens and sensor layer

Add camera faults to the element, or to the whole frame for a full-CG shot cut into footage, in this order: defocus, motion blur, bloom on highlights above a threshold, lens bend, fringing growing to the corners, vignette, softening to plate sharpness, grain, output transform. Every value is measured on the plate.

### Notes that hold on every route

- One tone map per source: the plate is already display-referred, so never pass it through AgX or an ACES view. Render the element through AgX once and move the element to the plate.
- `video.grade_match` takes only a reference, a video and a strength, fits one grade per shot and cannot be masked; use it as a first guess and keep it only when the result's mean colour lies between the element's and the plate's. The measured black and white scaling in step 7 stays the method.
- After the join, finish in this order: halation, diffusion, vignette, grain last. If the plate already has grain, regrain only the element and any denoised or painted regions, at the plate's measured strength.
- LUT files are applied in `sandbox.run`; the `lut3d` filter is not on the `ffmpeg.run` allowlist.
- Painted set extensions take their horizon and vanishing points from `video.camera_solve`'s camera, never by eye; keep projected paint farther than about 5 m from a moving camera.
- Sky replacement: a soft sky matte (from `image.geometry`), the new sky moved with the far background's track, and the foreground tinted 5 to 10 percent toward the new sky's colour.
- A replaced face, mouth or voice is an element like any other: apply the plate's grade, blur and grain after the people operation, pass a `video.segment` mask of any hand or object in front as the occlusion input of `video.face_replace`, and cut at shot changes before any people operation. Frame people so the face stays under about 45 degrees of turn.
- When a real person was changed, mark and credential the delivered file.

### Grade and finish

- **View transform:** The plate decides. Read its tags (`media.probe`); convert to BT.709 if needed. Render CG through AgX once, then match CG to the plate, never the plate to CG.
- **Contrast:** Match the insert's black and white points to the plate's local black and white near the insert; then mid-tones; then saturation.
- **Palette and saturation:** The plate's. Match a neutral patch within Delta E 3 and skin within Delta E 4.
- **Texture and order:** Give the insert the plate's faults in order: defocus and motion blur to match, lens distortion, light wrap, chromatic aberration, then regrain with the plate's measured grain so both layers share it. Grade the whole shot only after the join.
- **Measure:** Insert black and white within 0.015 and 0.03 of the plate's local values; grain energy of insert area equals the plate's within 20 %; edge has no light or dark fringe.
- **Apply with:** `video.grade_match`, `video.relight`, `sandbox.run` (`grade.py`), `blender.render`, `video.frames`, `ffmpeg.run`.

### Sound

- **Palette:** Production sound is the base. Clean dialogue as one track: denoise, high-pass and low-pass around the voice, find each harsh tone with a narrow swept band and cut it, lift highs gently, compress. Build each added effect in layers (attack, body, low weight, tail).
- **Tempo and rhythm:** No tempo. Effects follow the picture to the frame; music as the edit needs.
- **Mix and effects:** Worldise added sounds: the location's room response, high-cut with distance, the location's own ambience beneath, panned to screen position. Match noise floors across cuts. -14 LUFS social, -27 film; true peak under -1 to -2 dBTP.
- **Made with:** `audio.clean`, `sound.design`, `foley.events`, `mix.build` room and profiles, `ffmpeg.run` voice filters (`highpass`, `lowpass`, `equalizer`, `acompressor`, `agate`, `adeclick`, `alimiter`; it has no de-esser), `audio.adr`. To add: voice isolation, separation, room response from geometry.

### Operations and skills used today

`video.camera_solve`, `video.frames`, `video.segment`, `video.depth`, `video.relight`, `video.grade_match`, `video.interpolate`, `image.geometry`, `image.inpaint`, `image.remove_background`, `real2sim.fit_light`, `real2sim.fit_pose`, `measure.xray`, `blender.render`, `particles.batch`, `glsl.render`, `ffmpeg.run`, `sandbox.run`, `measure.visual`; skill `render-box-real2sim`; library HDRIs (1,015). The library has no element footage.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One simple object sits on a supplied still plate with a matching shadow, one frame.",
  "style": "Footage with VFX",
  "checks": [
    "the cube's shadow falls the same way as the plate's shadows",
    "black level of the cube matches the plate within 2 percent",
    "outside the cube and its shadow the frame equals the plate"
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
    "src/scene.py",
    "assets/plate.png"
  ]
}
```

- `src/look.md`: the look brief.
- `src/scene.py`: clears the startup scene, then loads the plate as the camera background and as an emissive plane behind the scene, adds a cube on a shadow-catcher ground, matches the key light's direction to the plate's shadows, sets the film transparent and composites object and shadow over the plate.
- `assets/plate.png`: the plate: one frame of the footage.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** `measure.visual` of the frame against `assets/plate.png` outside the object's mask; compare black levels in `sandbox.run`.

## Motion

- The plate's frame rate and shutter rule. Estimate the shutter from the length of blur streaks: streak length over distance moved per frame gives the open fraction (0.5 is a 180 degree shutter).
- Added animation is on ones, with physical timing (gravity 9.81 m/s², real speeds for the solved scale).
- Camera: never animated by hand; it comes from the solve. Added shake on a locked plate must move the plate and the element together.
- Flashes and sparks last 1 to 3 frames. Smoke lingers for seconds and drifts with one wind direction.

## Production

This style follows the `vfx-shot` production pipeline (lead skill `render-box-vfx-shot-on-footage`). The stages below change in this style; the rest run as that pipeline says: `breakdown`, `capture`, `turnover`, `previs`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `matchmove` | Choose 2D tracking when only screen position matters, 3D when the camera and lens must be solved. | `video.planar_track`, `video.corner_pin`, `video.camera_solve`, `image.calibrate` | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `prep` | Cut mattes with splines, keeping motion blur that matches spline speed (`video.segment`). | `video.segment` | `measure.visual`: each asset against its approved sheet within tolerance |
| `assets-anim` | - The plate's frame rate and shutter rule. | as the base stage | `measure.motion`: the exported camera or pose curve file (render.motion.v1) passes its jerk and limit blockers |
| `lighting` | Read the plate first: camera and lens data, clean plate, light, grain and motion blur. | `blender.render`, `measure.layout`, `measure.visual` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `comp` | **Kind of shot**: one of the sub-looks. It decides the route below. | `blender.preview`, `measure.visual`, `video.segment`, `image.inpaint` | `measure.visual`: `measure.visual` shows frames untouched outside the matte |
| `delivery` | Match grain and grade (`measure.grain`, `video.grade_match`) and review frame by frame. | `measure.grain`, `video.grade_match`, `media.probe`, `video.relight` | `measure.grain`: `measure.grain` of insert matches plate within tolerance |

No stage of this pipeline takes: Tempo and rhythm: No tempo. Effects follow the picture to the frame; music as the edit ... (`theme-tempo` in the studio pipeline); Palette: Production sound is the base. Clean dialogue as one track: denoise, high-pass ... (`score-sfx` in the studio pipeline); Mix and effects: Worldise added sounds: the location's room response, high-cut with ... (`mix` in the studio pipeline).

## Loop

**Look brief.** Footage with VFX adds these lines to `src/look.md`, each with a value: kind of shot, working space, what touches what, who passes in front, how real, length. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes footage with vfx look right"}`; `docs_list {q: "what goes wrong with footage with vfx"}`; `docs_list {q: "how do I check footage with vfx is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): **Solve quality**: reprojection error from `video.camera_solve` under 1.5 pixels and at least 90 percent of frames solved (the op's own blockers); **Slide**: track a feature on the plate next to the element and a feature on the element; their distance varies by under half a pixel; **Levels**: the element's 1st and 99th percentile values per channel lie within the plate's. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: **Solve quality**: reprojection error from `video.camera_solve` under 1.5 pixels and at least 90 percent of frames solved (the op's own blockers) · 2 the full palette, line and light on that still, check: **Slide**: track a feature on the plate next to the element and a feature on the element; their distance varies by under half a pixel · 3 motion at the look's own cadence (lookup), check: **Levels**: the element's 1st and 99th percentile values per channel lie within the plate's · 4 texture, grade and finish (lookup), check: **Grain**: the standard deviation in a flat area of the element matches a flat plate area of similar brightness within 20 percent; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: letters lighter or darker than the plate behind them by 3:1; add a soft shadow or a plate when the sky or floor is near their tone.
Measure on the render:
- **Solve quality**: reprojection error from `video.camera_solve` under 1.5 pixels and at least 90 percent of frames solved (the op's own blockers).
- **Slide**: track a feature on the plate next to the element and a feature on the element; their distance varies by under half a pixel.
- **Levels**: the element's 1st and 99th percentile values per channel lie within the plate's.
- **Grain**: the standard deviation in a flat area of the element matches a flat plate area of similar brightness within 20 percent.
- **Edge width**: the 10 to 90 percent rise across the element's edge is within one pixel of a comparable plate edge.
- **Before and after**: `measure.visual` between plate and result shows change only where the element and its shadow are.
- **Still plate camera**: on a locked-off shot or a still, `image.calibrate`'s horizon lies within 2 px of the plate's own horizon and its pitch and roll match the CG camera's to 0.5 degrees.
- **Destruction**: a break made with the `h_style_rbd_nodes` extension starts at the contact point in the solve, its first frame matches the unbroken object, and its pieces break in glued clusters rather than equal cells.
- **Credentials**: sign the delivered master last with `media.credentials` (source_type compositeWithTrainedAlgorithmicMedia when a generated element sits in the plate, composite otherwise); out/credentials.json says intact true, and a re-read of the handed-off copy still does.

Common failures:
1. The element floats. Fix: add the contact shadow and reflection; check scale against the solve.
2. Blacks do not match (milky or crushed element). Fix: per-channel black point from measurement, not by eye.
3. Too much grain, fringing or glow, the most common complaint in comment threads. Fix: cap each at the measured plate value.

## Not available yet

- OpenCV planar track and corner pin (proposed video planar_track): the missing op for inserts.
- Blender compositor through bpy: one scripted node tree for the pass order and the lens layer.
- ViTMatte: soft mattes with hair from `video.segment` masks.
- GeoCalib: focal length and distortion from a single frame, as the first guess for the solve.
- Lensfun and lensfunpy: measured distortion and vignette for known lenses.
- OpenColorIO and OpenImageIO: correct linear conversion and EXR passes.
- libcom: harmonisation and shadow generation for stills and simple inserts.
- DiffusionLight: a light probe estimated from one frame when no HDRI fits.
- TAPNext / TAPIR: point tracks for surfaces that bend.
- For the CG object in a tracked shot sub-look: Blender compositor through bpy, GeoCalib.
- For the Clean-up and removal sub-look: OpenCV planar track and corner pin, TAPNext / TAPIR (tapnet).
- For the Drawn effects on footage sub-look: TAPNext / TAPIR (tapnet).
- For the Element effects sub-look: CC0 element footage pack for the library, Blender Mantaflow (smoke, fire, liquid) through bpy.
- For the Green screen into a 3D set sub-look: ViTMatte.
- For the Oversized CG advert sub-look: Blender compositor through bpy.
- For the Set extension sub-look: Blender compositor through bpy.
- For the Sky replacement sub-look: ViTMatte.
- For the grade: wider `video.grade_match` (masks, CDL); libcom harmonise; film finish regrain; measure grade.

Not verified for this page:

- No composite was rendered. Round four confirmed in Blender's source the view-layer switches `use_pass_cryptomatte_object`, `use_pass_cryptomatte_material`, `pass_cryptomatte_depth` and light groups; the Mix RGB compositor node is gone (use the Mix node). Round six confirmed the other compositor node identifiers on the 5.3 release branch, and that the tree is now a node group assigned to `scene.compositing_node_group` ending in a Group Output (no Composite node). What waits for a render is only whether the tree runs as written.
- The interactive-light values come from one After Effects tutorial in display space; in linear light they need converting.
- `blender.render` exposes only `passes: true` (a depth EXR in metres along the view axis, an object-index image, and camera matrices in `passes.json`) and `format: OPEN_EXR`. Shadow, reflection, Cryptomatte and light-group passes are not parameters; they must be set up in the scene script and written by its own compositor file outputs, which is unverified.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: values come from tutorials for other tools; nothing was rendered.
- Sound: tutorial transcript. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From sideshowroberto/vfx-agent-toolkit/plugins/blender-vfx/skills/blender-compositing (MIT).**
- `scene.node_tree` is gone: use `scene.compositing_node_group`, creating it when None with `bpy.data.node_groups.new("Compositor", 'CompositorNodeTree')`.
- `CompositorNodeComposite` is gone: the tree's output is a group output; the render result follows `scene.render` settings. `CompositorNodeMapRange` is gone (use Math nodes); `CompositorNodeColorRamp` is gone from 4.5 (use `ShaderNodeValToRGB`, same API).
- Glare settings are **input sockets**, not node properties (`glare.glare_type`, `.threshold` do not exist). EEVEE bloom is this Glare node.
- Multilayer EXR is not a main render format: write it from a File Output node, which now takes `directory` and `file_name` and gains inputs through `file_output_items.new(socket_type='RGBA', name='Combined')` (types FLOAT, RGBA, VECTOR, INT, BOOLEAN); `base_path` and `file_slots` are gone. End `file_name` with a dot or the frame number runs into the name.
- Agent loop: **look up** before **write source**: every compositor script first checks which of the two APIs the image's Blender has (`hasattr(scene, "compositing_node_group")`).
- Does not transfer: the MCP calls.
- ```python
- # from sideshowroberto/vfx-agent-toolkit (MIT), adapted
- tree = scene.compositing_node_group
- if tree is None:
    tree = bpy.data.node_groups.new("Compositor", 'CompositorNodeTree')
    scene.compositing_node_group = tree
- ```

**From https://www.youtube.com/watch?v=RxD6H3ri8RI (cited; nothing copied).**
- **What it teaches**: Footage placed in 3D space, not layered in 2D. Ian Hubert, 2.3M views.
  - Put the footage on rough geometry as an emissive image texture. With Window coordinates it fills the camera view; set enough frames and auto refresh on the image.
  - To make it stick, add a UV Project modifier with the camera as projector and read the UV map in the material; subdivide the mesh and set the modifier's aspect to the footage. A second camera can then move a little, staying near the original position.
  - The emissive footage lights digital objects from the right direction. Digital lights do not change it.
  - A person shot on green: a plane whose origin is at the camera; slide it along its own axis and scale it, and size and distance cancel in the camera's view, so its depth can be set to fit the scene.
  - Parent a new camera to the tracked one to add movement on top. Mask out rubbish with an animated mask before keying.
- **Operations**: `video.camera_solve`, `video.segment` (the matte), `blender.render`.
- **Agent loop**: write source, render, judge (from the original camera the projected frame equals the source frame).
- **Does not transfer**: the add-on it mentions for importing planes.

## Sources

- https://www.youtube.com/watch?v=IvyfdxkABKU (tracking), https://www.youtube.com/watch?v=PVSVVUChRP0 (reflections), https://www.youtube.com/watch?v=twEVqozvpMk (AOVs and light groups), https://www.youtube.com/watch?v=wPwjQDMUjqY (muzzle flashes), https://www.youtube.com/watch?v=-G35kjDIY3M (screen replacement)
- https://www.reddit.com/r/vfx/comments/st3s8s/, https://www.reddit.com/r/blender/comments/1i3ofcm/why_i_composite_my_blender_renders_in_nuke/, https://www.reddit.com/r/vfx/comments/1s4e5jj/solo_short_film_vfx_breakdown_of_a_6minute_hybrid/
- https://studio.blender.org/training/track-match-2/
- CG object in a tracked shot: https://www.youtube.com/watch?v=vB07Bws8bmY
- CG object in a tracked shot: https://www.youtube.com/watch?v=bwPKjf0bfG4
- Clean-up and removal: https://www.youtube.com/watch?v=ohd3TYzX4uI
- Clean-up and removal: https://www.youtube.com/watch?v=YIP7TbNvkOM
- Drawn effects on footage: https://www.youtube.com/watch?v=9ytf-Ujpr9g
- Drawn effects on footage: https://www.youtube.com/watch?v=f_3TlIfgXqI
- Element effects: https://www.youtube.com/watch?v=SsViAvVYoMQ
- Element effects: https://www.youtube.com/watch?v=AOcxfvt5aDU
- Green screen into a 3D set: https://www.youtube.com/watch?v=OCt1ijvfVr8
- Green screen into a 3D set: https://www.youtube.com/watch?v=DVvR7s5D22Y
- Oversized CG advert: https://www.youtube.com/watch?v=LbD0pzsHZbo
- Oversized CG advert: https://www.youtube.com/watch?v=kqYmF-pOZc4
- Set extension: https://www.youtube.com/watch?v=1XKu9CmUsOU
- Set extension: https://www.youtube.com/watch?v=X9jqqjG8sqg
- Sky replacement: https://www.youtube.com/watch?v=zwjjSngXCfQ
- Sky replacement: https://www.youtube.com/watch?v=3ZtuloHefys
- Grade: https://www.youtube.com/watch?v=fP2kn95pjQI
- Grade: https://www.youtube.com/watch?v=Ln0Ub-HgNgA
- Sound: https://www.youtube.com/watch?v=LXTwhlf3Qas
- **Practice restated from** https://github.com/sideshowroberto/vfx-agent-toolkit (MIT)
- **Practice restated from** https://www.youtube.com/watch?v=RxD6H3ri8RI (cited; nothing copied)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`, `assets/plate.png`) once · search: "Footage with VFX", "vfx", "world.render.json"
2. **Fix the look** (write kind of shot, working space, what touches what, who passes in front, how real, length to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview`, `video.camera_solve` · world `world_change` · check: **Solve quality**: reprojection error from `video.camera_solve` under 1.5 pixels and at least 90 percent of frames solved (the op's own blockers) · search: "visual effects", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "CG object in a tracked shot", "Set extension"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/camera.py`, `src/pieces/cg.py`, `src/pieces/comp.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build track** on its own branch (`src/pieces/camera.py`: the solved camera from the plate; rendered alone with the trunk's op and params) · ops `blender.preview`, `real2sim.fit_light`, `image.inpaint` · world `world_branch`, `world_change` · check: **Slide**: track a feature on the plate next to the element and a feature on the element; their distance varies by under half a pixel · search: "footage with vfx track"
6. **Build cg** on its own branch (`src/pieces/cg.py`: the CG element and its light; rendered alone with the trunk's op and params) · ops `blender.preview`, `real2sim.fit_light`, `image.inpaint` · world `world_branch`, `world_change` · check: **Slide**: track a feature on the plate next to the element and a feature on the element; their distance varies by under half a pixel · search: "footage with vfx cg"
7. **Build comp** on its own branch (`src/pieces/comp.py`: shadow catcher, grain and grade match; rendered alone with the trunk's op and params) · ops `blender.preview`, `real2sim.fit_light`, `image.inpaint` · world `world_branch`, `world_change` · check: **Slide**: track a feature on the plate next to the element and a feature on the element; their distance varies by under half a pixel · search: "footage with vfx comp"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render`, `video.grade_match`, `measure.visual` · world `world_change` · check: every item under Checks, legible text included · search: "Footage with VFX grade", "Footage with VFX sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`track` builds `src/pieces/camera.py`; `cg` builds `src/pieces/cg.py`; `comp` builds `src/pieces/comp.py` · merge order: track first (everything sits on the camera), then CG, then comp; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: `assets/plate.png` never merges and nobody but trunk changes it; light values both changed are settled by `real2sim.fit_light` evidence. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the CG object in a tracked shot sub-look's values into `src/look.md`, take-b the Set extension values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
