---
name: splat-and-scanned-reality
title: Splat and scanned reality
description: A real place or object captured from photographs and shown as Gaussian splats or a scanned mesh, so the camera can fly through something that was only filmed.
aliases: gaussian splat, gaussian splatting, 3dgs, splats, photogrammetry, 3d scan, scanned object, nerf look, point cloud, volumetric capture, fly-through of a scan, scanned room, 高斯泼溅, 三维扫描, 点云, phone scan, 3d capture
not: Elements added to an ordinary filmed plate belong to Footage with VFX.
---

# Splat and scanned reality

A real place or object captured from photographs and shown as a cloud of soft coloured blobs (Gaussian splats) or as a scanned mesh, so the camera can fly through something that was only filmed. The look is real colour and light with slightly dissolving edges, often with the capture's own flaws used as style.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Free-camera fly-through.** A captured place flown with a smooth new path inside the captured range; 30,000 training steps; Standard view transform; no added objects. Also called fake drone shot, fpv from phone, impossible camera. Differs by: 80 to 120 sharp views with travel; 30,000 training steps for final; New path stays inside the captured range; speed eased; Standard view transform. Route: Today: `video.camera_solve` > `splat.train` > `splat.camera_path` > `blender.render`. Tell it apart by: Held-out view score at least 30 dB; No floaters crossing the lens: no near-camera blobs over 5 percent of frame; Path is smooth: camera acceleration bounded.
- **Moving capture.** A performance captured from several cameras and replayed from any angle; needs a multi-camera rig and per-frame or 4D training. Also called 4d gaussian splatting, volumetric video, holographic video. Differs by: Several synchronised cameras; per-frame or 4D training; Not offered today. Route: Today: not offered today. Tell it apart by: Not applicable until a route exists.
- **Photoscanned object.** A textured mesh rather than splats: relightable, cleaned and decimated, turntable or placed in a scene. Also called photogrammetry, 3d scan model, scanned prop. Differs by: Mesh with texture, decimated to under 500,000 faces; Relit with scene lights; baked shadows removed where possible; Turntable or placed in a scene. Route: Today: `real2sim.reconstruct` or mesh from photos > `blender.render`; EEVEE route (GPU machines, being built): Works in both engines. Tell it apart by: Closed mesh, no missing textures in `blender.check`; Responds to light: brightness changes with light rotation; Silhouette matches the capture.
- **Point cloud look.** Points of 1 to 3 px with depth-fading size and colour, dark background, slow drift; density 50,000 to 500,000. Also called lidar aesthetic, dots scan, animated point cloud. Differs by: Points 1 to 3 px, size and brightness fading with depth; 50,000 to 500,000 points on black; Slow drift or orbit. Route: Today: `image.geometry` or `video.camera_solve` points > glsl or `blender.render`. Tell it apart by: Background over 70 percent black; Point size falls with depth; Shape readable from the cloud.
- **Scan with CG added.** A mesh object inside a splat scene with a proxy floor for shadows; splats keep baked light, so the object is lit to match. Also called splat vfx, object in a scan. Differs by: Proxy floor or mesh for shadows and occlusion; Object lit to match the scan, since splats ignore lights; Depth pass used for layering. Route: Today: `splat.train` > `splat.proxy` > `blender.render` (splats plus mesh, proxy.py as script). Tell it apart by: Object casts a shadow on the proxy; Object is hidden where scan geometry is in front; Object's brightness within 10 percent of nearby scan surfaces.
- **Splat dissolve and transition.** Splats scattered, shrunk or flowed by a noise field over 12 to 48 frames, used as a transition between two places. Also called gaussian splat effect, particle scan transition, dreamy scan. Differs by: Per-splat offset and scale from a noise field over 12 to 48 frames; Opacity falls with scale; splats never pop; Used between two scans or from scan to black. Route: Today: `splat.train` > `splat.animate` > `blender.render`. Tell it apart by: Splat count constant until opacity reaches zero; Midpoint frame differs from both ends; No single-frame jumps in brightness over 10 percent.

## What makes it read

1. Light is baked in. Shadows and highlights are those of the capture and do not follow new lights; say so in the plan and add light on top rather than trying to remove it.
2. The camera moves. A splat seen from a fixed view is just a photograph; a slow travel of at least 5 to 10 percent of the scene's size shows the depth.
3. The camera stays near where pictures were taken. Outside the captured views the scene breaks into streaks and floating blobs ("floaters").
4. Edges are soft and fine detail shimmers slightly. This is the signature; sharpening it away removes the look.
5. Colour is shown as captured. Use a plain (Standard) view transform, not a filmic one, or the scene looks washed out.
6. The scene has a boundary. Crop to a box or sphere, or fade density with distance, so the ragged outer shell is not on show.
7. For dissolving looks, splats move along smooth fields and change size with opacity; they never pop.
8. Added objects need a stand-in mesh of the scene to cast shadows on and be hidden by, because splats alone give no surface.

## Define the look first

- **Source**: a video orbit, a set of photographs, one still, or a made scene rendered to pictures. Default: a 10 to 30 second video moving around the subject.
- **Shown as**: splats (default), mesh, or points.
- **Clean or stylised**: default clean with a soft boundary fade.
- **Camera path**: default a slow arc of 30 to 60 degrees inside the captured views, or the solved camera itself smoothed.
- **Background**: default black or a flat colour outside the crop; the captured surroundings only when they were captured well.
- **Added elements**: none by default; if any, plan the stand-in mesh and shadow.
- **Delivery**: a video (default), or an interactive page.

## Build it

### Cycles route

1. Name `splats.ply` in `blender.render`'s splats input together with the solved cameras; it draws from the same world as the solve. Set the view transform to Standard.
2. New camera path: `splat.camera_path` with the splats and the solve's `cameras.json` plans an orbit, dolly, push-in or a smoothed ride along the capture, writes `camera_path.py` for `blender.render`'s script, and fails `near_capture` or `facing_capture` when a frame strays more than half a scene radius, or turns more than 45 degrees, from the captured views.
3. Crop: delete or hide splats outside a box or sphere, or multiply opacity by a falloff from the subject's centre (full inside radius r, zero at 1.3 r).
4. Remove floaters: drop splats with very low opacity (under 0.05), very large scale (above the 99th percentile), or that lie far from the solved point cloud.
5. Dissolve effects are per-splat edits before drawing: `splat.animate` mode `dissolve` scatters each splat along its own direction as its opacity falls, mode `reveal` sweeps a plane that hides the splats past it and scatters those in its band, and mode `field` carries them through a velocity grid a simulation wrote (`sandbox.run` writes the .npz). Pass its `splat_motion.py` as `blender.render`'s script with `motion.npz` among the inputs.
6. Adding a CG object: `splat.proxy` on the splats or the solve's `points.ply` fits the ground plane and a height field and writes `proxy.py`, which makes it a shadow catcher; render the object with a shadow catcher against it, render the splats separately, and composite: splats, multiplied shadow, object. Depth from the proxy decides what hides what.
7. Light on top: splats cannot be relit, but a light can be added. Multiply the splat render by a soft light pass rendered on the proxy mesh.

### Capture to splats

1. Check the capture: sharp frames, steady exposure, the camera travelling rather than turning on the spot, 60 to 80 percent overlap between neighbours. Motion blur and a pure pan both fail.
2. `video.camera_solve` on the clip: `count` 100 to 300 frames spread over the move, `step` to skip near-duplicates. It writes `cameras.json` and `points.ply`. If it refuses with CAMERA_SOLVE_UNRELIABLE, the capture is the problem; do not go on.
3. `splat.train` with `cameras`, the same `video` or `frames`, and `points` from the solve as the starting cloud. `steps` 7,000 for a first look (about 77 s on an L4), 12,000 to 30,000 for a final (measured there: 28.9 dB at 7,000, 33.8 dB at 12,000, 38.4 dB at 30,000 on a rendered room). `max_side` 1280 by default, up to 1920. `sh_degree` 3 keeps view-dependent shine; 0 gives flat colour and a smaller file.
4. The op holds out one picture in eight and refuses the result below 22 dB PSNR or 0.70 SSIM. Read `out/preview.png` and `out/metrics.json` before using the splats.
5. One still instead of a capture: `image.geometry` for metric depth, then `image.lift_to_splat`. This gives one flat splat per pixel seen from the original camera; move the camera only a few degrees.

### Photogrammetry mesh

The skill `render-box-3d-assets` builds a textured mesh from photographs (MVE with mvs-texturing in `sandbox.run`). Shade it as emission with the texture for the as-scanned look, or as a diffuse surface under new light with roughness 0.6 to 0.8 for the relit look. Decimate to under 500,000 faces for rendering.

### In a page

A splat can be drawn in a Three.js page for interactive delivery or for shader effects on the splats. `web.capture` draws with software WebGL, so keep the splat count low (under roughly 300,000) and test one frame with `web.snapshot` first. A captured video from Blender is the safer route for a film.

### Point cloud look

Render `points.ply` as small discs or squares (2 to 4 pixels) with their own colours on black. Reveal by sweeping a plane through the cloud, or by distance from a moving point. Additive blending gives the scanner look.

### Grade and finish

- **View transform:** None for the splat: its colours are baked display colours and scene lights do not change it. Render meshes through AgX and match them to the splat.
- **Contrast:** Whatever the capture had. Correct it only globally (exposure, white balance) with a CDL or LUT on the rendered frames.
- **Palette and saturation:** The capture's. Lower saturation 5 to 10 % if floaters show coloured fringes.
- **Texture and order:** Hide scan faults instead of adding more: slight diffusion and depth-of-field blur on far, sparse regions; grain 0.15 to mask splat softness; vignette to hide ragged borders. Avoid sharpening, which reveals splat edges.
- **Measure:** White balance on a neutral surface within Delta E 3; inserted meshes' black and white against nearby splat regions; no clipped highlights baked in (if there are, they cannot be recovered).
- **Apply with:** `blender.render` (`splats`), `splat.train`, `image.lift_to_splat`, `sandbox.run` (LUT), `video.grade_match`.

### Sound

- **Palette:** The recorded place itself: its real ambience, captured or rebuilt in layers (air, distant activity, near details), so the scan feels inhabited. Under it a soft drone or slow pad; particles and point clouds get a faint granular shimmer when they scatter or assemble.
- **Tempo and rhythm:** Beatless, or 60 to 80 bpm. Camera moves are slow; sound changes with position, not with cuts.
- **Mix and effects:** Spatial sound matters most: place sources at their positions in the scan and move the listener with the camera, so near things pass by. Keep it natural and wide; a long gentle fade in and out. -18 to -16 LUFS.
- **Made with:** `sound.spatial` (binaural from source positions and the camera path), `sound.cues` ambience, `sound.patch` (granular shimmer), `mix.build`. Library: ambience.

### Operations and skills used today

`video.camera_solve`, `splat.train` (Brush, Apache-2.0), `splat.camera_path`, `image.geometry`, `image.lift_to_splat`, `blender.render` (splats input), `real2sim.reconstruct`, `measure.xray`, `model.preview`, `sandbox.run`, `web.capture`; skills `render-box-3d-assets` and `render-box-real2sim`.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "A cloud of soft coloured points standing in for a scan, seen from a slow orbit position, one still.",
  "style": "Splat and scanned reality",
  "checks": [
    "the surface reads from the points alone",
    "no hard polygon edge is visible",
    "colour varies point to point"
  ],
  "op": "blender.preview",
  "params": {
    "script": "src/scene.py",
    "frame_start": 1,
    "frame_end": 1,
    "samples": 8
  },
  "sources": [
    "src/look.md",
    "src/scene.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/scene.py`: clears the startup scene, then builds a point cloud of a few thousand points on a simple surface with per-point colour, renders points as small soft discs with emission, and sets a 35 mm camera; a real scan replaces the generated points once one is in `assets/`.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** `image.sheet` at full size and one crop; `measure.visual` against the reference board.

## Motion

- 24 or 30 fps on ones. Slow, continuous camera travel: 0.2 to 0.5 m/s at room scale, eased at both ends.
- Hold the full clean scene for at least a second before or after any dissolve so the viewer knows what it was.
- Dissolves take 1 to 2 seconds and travel across the scene in one direction.
- Avoid fast rotation: view-dependent colour and soft edges flicker under it.
- Cuts between scans work better than long moves that leave the captured area.

## Production

This style follows the `vfx-shot` production pipeline (lead skill `render-box-vfx-shot-on-footage`). The stages below change in this style; the rest run as that pipeline says: `breakdown`, `capture`, `previs`, `prep`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `turnover` | Inspect and edit the splat in a splat editor, and set camera keyframes. | as the base stage | `measure.cuts`: hard cuts land on the planned cut times |
| `matchmove` | Solve cameras and check the registered images (`video.camera_solve`). | `video.camera_solve`, `splat.camera_path`, `measure.visual` | `measure.visual`: **Colour**: a frame rendered from a captured camera matches its photograph (`measure.visual`). |
| `assets-anim` | Capture with heavy overlap under similar illumination, from several viewpoints. | `splat.train`, `measure.layout`, `measure.grade` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `lighting` | Differing exposure or lighting between shots. | `blender.render` | `measure.grade`: White balance on a neutral surface within Delta E 3; inserted meshes' black and white against nearby splat ... |
| `comp` | **Source**: a video orbit, a set of photographs, one still, or a made scene rendered to pictures. Default: a 10 to 30 second video moving around the subject. | `blender.preview`, `sandbox.run` | `measure.grade`: White balance on a neutral surface within Delta E 3; inserted meshes' black and white against nearby splat ... |
| `delivery` | View transform: None for the splat: its colours are baked display colours and scene lights do not change it. Render meshes through AgX and match them to the splat. | `measure.visual`, `media.verify`, `blender.render`, `splat.train` | `measure.visual`: held-out view error within tolerance (`measure.visual`) |

No stage of this pipeline takes: Tempo and rhythm: Beatless, or 60 to 80 bpm. Camera moves are slow; sound changes with ... (`theme-tempo` in the studio pipeline); Palette: The recorded place itself: its real ambience, captured or rebuilt in layers ... (`score-sfx` in the studio pipeline); Mix and effects: Spatial sound matters most: place sources at their positions in the scan ... (`mix` in the studio pipeline).

## Loop

**Look brief.** Splat and scanned reality adds these lines to `src/look.md`, each with a value: source, shown as, clean or stylised, camera path, background, added elements, delivery. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes splat and scanned reality look right"}`; `docs_list {q: "what goes wrong with splat and scanned reality"}`; `docs_list {q: "how do I check splat and scanned reality is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): **Training quality**: held-out PSNR and SSIM from `splat.train` (22 dB and 0.70 are the floor; aim for 28 dB and 0.9 for a hero scene); **Path safety**: every rendered camera lies within a set distance of some captured camera and looks within about 30 degrees of it; **Floaters**: sample frames along the path and look for isolated blobs against the background outside the crop; none should cross the subject. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: **Training quality**: held-out PSNR and SSIM from `splat.train` (22 dB and 0.70 are the floor; aim for 28 dB and 0.9 for a hero scene) · 2 the full palette, line and light on that still, check: **Path safety**: every rendered camera lies within a set distance of some captured camera and looks within about 30 degrees of it · 3 motion at the look's own cadence (lookup), check: **Floaters**: sample frames along the path and look for isolated blobs against the background outside the crop; none should cross the subject · 4 texture, grade and finish (lookup), check: **Temporal steadiness**: frame-to-frame difference stays smooth along the path; spikes mark popping; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: words are a clean overlay set after the splat or scan, never splatted themselves.
Measure on the render:
- Signature: run `measure.grade` with `style: "splat-and-scanned-reality"` on each still; it checks splat speckle breaks every surface (`tone.flat_share` at least 50); a fine speckle left by the splats (`texture.grain` 0.15 to 3). A take that fails it does not read as this style, however its colours look.
- **Training quality**: held-out PSNR and SSIM from `splat.train` (22 dB and 0.70 are the floor; aim for 28 dB and 0.9 for a hero scene).
- **Path safety**: every rendered camera lies within a set distance of some captured camera and looks within about 30 degrees of it.
- **Floaters**: sample frames along the path and look for isolated blobs against the background outside the crop; none should cross the subject.
- **Temporal steadiness**: frame-to-frame difference stays smooth along the path; spikes mark popping.
- **Colour**: a frame rendered from a captured camera matches its photograph (`measure.visual`).

Common failures:
1. Streaks and fog when the camera leaves the captured views. Fix: shorten the path or capture more.
2. A washed-out picture. Fix: Standard view transform.
3. The solve fails or the splats are mush. Fix: a better capture (more travel, less blur); more training steps do not rescue a bad solve.

## Not available yet

- Gaussian-Splat-Lite (Apache-2.0): a Three.js splat renderer for pages and interactive pieces; needs a test under software WebGL.
- KIRI 3DGS Render add-on (GPL-2.0, inside Blender): a reference for crop, colour edit and animated splat modifiers; rebuild the useful effects as our own node group.
- GeoCalib: a focal length guess from one frame to steady the solve.
- LightGlue: stronger feature matching for hard captures.
- OpenVDB: turning splat density into a volume or a rough mesh for shadows.
- For the Free-camera fly-through sub-look: Gaussian-Splat-Lite.
- For the grade: wider `video.grade_match`; measure grade.

Not verified for this page:

- Nothing was trained or rendered. The step counts and scores are the op's own published measurements on a rendered room, not on filmed captures.
- Read from `blender.render`'s row: `splats` is a list of up to 16 input files (.ply in the 3D Gaussian splatting layout, or .spz); each becomes a point cloud named by its file in a Splats collection before the script runs; splats keep their baked colour and ignore scene lights; meshes and splats hide each other correctly and the depth pass carries splat depth (786,769 splats at 1080p and 64 samples took 1.0 s a frame on an L4).
- The splat-count limit for `web.capture` is an estimate.
- `splat.animate` and `splat.proxy` were tested on made point sets only; their Blender scripts have not run in Blender.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: No tutorial read; facts about splat lighting are from the `blender.render` guidance. Nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From jaccen/Awesome-Gaussian-Skills (Apache-2.0, 209 stars; CLAUDE.md read).**
- A skill pack for Gaussian splatting work: a method table (`data/methods.json`, 1,164 methods in 26 categories), a training debugger skill with 60+ runtime failure patterns (VRAM, convergence), a code reviewer with 104 bug patterns, and an MCP server.
- For us: the training-debugger patterns are the missing **judge** notes for `splat.train` (Brush) results: floaters, exploding scale, under-reconstruction and their causes. The next thread should read that repository's 3dgs-training-debugger skill page and port only the symptoms visible in a render.
- Agent loop: **judge**, **look up**. Does not transfer: research-paper skills.

## Sources

- https://www.reddit.com/r/vfx/comments/1ssa2ii/ and https://cglounge.studio/journal/gaussian-splatting-for-vfx (splats in VFX: baked light, relighting by adding light)
- https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite, https://github.com/Kiri-Innovation/3dgs-render-blender-addon
- Free-camera fly-through: https://www.youtube.com/watch?v=4mT1KQfhWCs
- Free-camera fly-through: https://www.youtube.com/watch?v=hY4pIimU5cE
- Moving capture: https://www.youtube.com/watch?v=BHe-BYXzoM8
- Moving capture: https://www.youtube.com/watch?v=X8yRlA7jqEQ
- Photoscanned object: https://www.youtube.com/watch?v=k4NTf0hMjtY
- Photoscanned object: https://www.youtube.com/watch?v=dKo0rWXVAlc
- Point cloud look: https://www.youtube.com/watch?v=KDFEaLAjQkI
- Point cloud look: https://www.youtube.com/watch?v=3xNk2FgFKiM
- Scan with CG added: https://www.youtube.com/watch?v=ERuRMOVO58Q
- Scan with CG added: https://www.youtube.com/watch?v=CniycUnvcX4
- Splat dissolve and transition: https://www.youtube.com/watch?v=hc3FXJ4MH4o
- Splat dissolve and transition: https://www.youtube.com/watch?v=ERuRMOVO58Q
- Sound: https://en.wikipedia.org/wiki/Field_recording

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Splat and scanned reality", "gaussian splat", "world.render.json"
2. **Fix the look** (write source, shown as, clean or stylised, camera path, background, added elements, delivery to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: Signature: run `measure.grade` with `style: "splat-and-scanned-reality"` on each still; it checks splat speckle breaks every surface (`tone.flat_share` at least 50); a fine speckle left by the splats (`texture.grain` 0.15 to 3) · search: "gaussian splatting", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Free-camera fly-through", "Point cloud look"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/scan.py`, `src/pieces/cg.py`, `src/pieces/camera.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build scan** on its own branch (`src/pieces/scan.py`: the scan placed in the scene; rendered alone with the trunk's op and params) · ops `blender.preview`, `splat.camera_path` · world `world_branch`, `world_change` · check: **Training quality**: held-out PSNR and SSIM from `splat.train` (22 dB and 0.70 are the floor; aim for 28 dB and 0.9 for a hero scene) · search: "splat scan"
6. **Build cg** on its own branch (`src/pieces/cg.py`: CG added to the scan; rendered alone with the trunk's op and params) · ops `blender.preview`, `splat.camera_path` · world `world_branch`, `world_change` · check: **Training quality**: held-out PSNR and SSIM from `splat.train` (22 dB and 0.70 are the floor; aim for 28 dB and 0.9 for a hero scene) · search: "splat cg"
7. **Build camera** on its own branch (`src/pieces/camera.py`: the camera path; rendered alone with the trunk's op and params) · ops `blender.preview`, `splat.camera_path` · world `world_branch`, `world_change` · check: **Training quality**: held-out PSNR and SSIM from `splat.train` (22 dB and 0.70 are the floor; aim for 28 dB and 0.9 for a hero scene) · search: "splat camera"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render`, `measure.xray` · world `world_change` · check: every item under Checks, legible text included · search: "Splat and scanned reality grade", "Splat and scanned reality sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`scan` builds `src/pieces/scan.py`; `cg` builds `src/pieces/cg.py`; `camera` builds `src/pieces/camera.py` · merge order: scan, then CG, then camera; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: the scan file never merges and only trunk changes it; scale and alignment are trunk's `src/scene.py`. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Free-camera fly-through sub-look's values into `src/look.md`, take-b the Point cloud look values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
