---
name: render-studio-previs
description: Block a shot in headless Blender with grey clay, real lenses and timed cameras, then prove its framing, timing and geometry by numbers before anything costly is made from it. Load it after the animatic lock for every in-engine (route A or E) shot and every shot whose camera moves.
---

# Previs: clay layout that fixes camera, staging and timing

**Stage 9, id `previs-<shot>`.** From `render-studio-animatic` (the locked timing); hands to
`render-studio-assets-matte`.

Previs turns a locked board and shot card into a measured 3D layout: where each thing stands in metres, which lens
sees it, how the camera moves frame by frame. Its frames are never the film; its **numbers** are. `camera.json`, the
depth grids and the clay frames become the anchors' source, the matte painter's guide lines and the reference clip
that route B follows. Read `render-box-blender` for the Blender calls and `render-studio-frames-are-film` for the
owner rule. The `previs.render` op takes a scene text (lenses, marks, `human.build` figures, a physics trace), renders clay or lit Cycles frames (EEVEE only on a GPU machine) and scores framing, the 180-degree line, eyelines, exposure and shutter blur in its `metrics.json`; `render ops` has its guidance.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome
on a frame, and no text labels in previs either. A proxy's facing is shown by a geometry arrow, never a word. Picture
and sound carry the story. Evidence sheets (contact sheets, side-by-sides) carry timecodes; they are evidence, not frames.

**Who gets previs.** Only shots on route A or E, and shots whose card `move` is not `static`. A static route B or C
shot goes from its board straight to `render-studio-anchors`.

**The studio kit** (`sheets <kind>`, `not-slide`) is the `render/studio/` package: send it as call inputs
(`kit.kit_inputs()`, uploaded once per kit version) and run
`sandbox.run {runtime: "python", entry: "studio_main.py", argv: [<command>, "spec.json"]}`. Spec fields are in
`docs/agents.md#the-studio-kit` and `render-studio-frames-are-film`.

**Blender first.** Check that `ops_list` offers `blender.preview` before any Blender call; on the open image an
operator enables it with `/opt/render/blender.sh enable-blender` (see `render-box-blender`).

## Inputs

- `animatic/cuts.json` (`studio.cuts.v1`, locked): a shot's frame in is its cut, its frame out the frame before the
  next cut, at 24 fps. Copy them into `previs/shots.json`; never retime here.
- `shots/<id>.json` (`studio.shot.v1`): copy `id` (`S<nn>`), `route`, `lens` (mm), `move` and `move_detail`,
  `axis_side` (`A`, `B` or `on`), `size` and `handles_frames` unchanged, in the card's own spelling. Previs covers
  the clip range: frame in minus `handles_frames` to frame out plus `handles_frames` (0 on route A).
- `boards/<id>.png`, `props.json` and character heights from the bible, location plates from
  `look/locations/<loc>/`.

## Artefacts

| File | What |
|---|---|
| `previs/shots.json` | The declarative shot list ([shots.template.json](shots.template.json)). The model edits only this and the builder. |
| `previs/build_previs.py`, `dump_previs.py` | Your builder (JSON in, scene out, seeded) and your measuring dump; both import `bpy` |
| `previs/previs.blend` | The saved scene, one camera `CAM_<shot>` per shot, markers at every frame in. |
| `previs/frames/<shot>/frame_NNNN.png` | Clay frames, 960x540, Cycles at 8 samples. |
| `previs/camera/<shot>.json` | Per-frame lens, sensor, 4x4 world matrix, shift, focus distance, subject boxes in 0..1. |
| `previs/depth/<shot>_f<frame>.png` | 160x90 16-bit depth for the kit's `pixel.depth`: larger is farther, normalised p1..p99, 65535 = no hit; first, middle, last clip frame |
| `previs/report.json` | `studio.report.v1` envelope from the shipped [previs_checks.py](previs_checks.py) |
| `previs/dump.json` | Your dump's raw numbers per clip frame, depth in metres included (the matte brief reads it) |
| `previs/<shot>_ref.mp4` | H.264, no audio, 2-15 s: route B's camera reference (only for route B shots). |

## The loop

1. **Plan before geometry.** Write `previs/shots.json`: metric units, Z up, origin at one named landmark (the set's
   back-left floor corner), every object's position and bounding box in metres, so nothing floats or clips. Set
   blocks are boxes, props are named-part primitives, actors are 1.7 m proxies (capsule body, head sphere at eye
   height, a cone arrow for facing) plus a head object `ACT_<char>_head`. Heights come from the bible. Each
   scene's `line_of_action` runs between two floor points with side `A` on its left, seen from the first to the second.
2. **Build in numbered stages,** each its own function in `build_previs.py`: (1) units, clear the factory scene,
   collections `01_SET`, `02_PROPS`, `03_ACTORS`, `04_CAMERAS`, `05_LIGHTS`; (2) blocks with one clay material
   (Principled, base colour 0.40 linear grey, roughness 0.6); (3) cameras: `lens` from the card, `sensor_fit`
   `HORIZONTAL`, `sensor_width` 36 mm, keyframes with Bezier interpolation, a marker named `<shot>` at each frame in
   with `marker.camera = CAM_<shot>`; (4) actor moves as rigid keyframed transforms, start and end from the board, camera and actor keys spanning the clip range;
   (5) one plain sun at 3 degrees angle plus world strength 0.3, so clay reads (real lighting is `render-studio-lighting`).
   Names follow `SET_`, `PRP_`, `ACT_`, `CAM_`, `LGT_` plus lower-case words (shot ids keep `S<nn>`). Every part is a named object, not one
   merged mesh: a later fix moves one part, not the whole set.
3. **Build and check before rendering.** One sandbox call:
   `sandbox.run {runtime: bash, entry: run_checks.sh, argv: []}` with inputs [run_checks.sh](run_checks.sh),
   `build_previs.py`, `dump_previs.py`, [previs_checks.py](previs_checks.py), `shots.json` and `cuts.json`. Blender
   builds `out/previs.blend`, your dump writes `out/dump.json` (format in `previs_checks.py`'s docstring), and the
   shipped checks decide every id below and write `out/report.json`, `out/camera/` and `out/depth/` (at most 64
   outputs, so at most 15 shots a call). `blockers_failed` must be empty; fix the JSON or the builder, never a band.
   The dump reads every number from the scene, per clip frame, with each shot's own `CAM_<id>` (handle frames overlap
   the neighbours' markers): subject boxes from `bpy_extras.object_utils.world_to_camera_view` on each
   bounding-box corner; overlaps from `mathutils.bvhtree.BVHTree.FromBMesh(...).overlap()` on world-space meshes at
   the first, middle and last clip frame; depth in metres from `scene.ray_cast` through a 160x90 grid spanning
   `camera.data.view_frame()`; camera inside a mesh by an odd count of upward ray hits. Files that import `bpy` are
   GPL-3.0-or-later and never live in this repository (ours are in render-box-blender), so they stay yours, in the world.
4. **Render clay frames.** One call for each shot's clip range:
   `blender.preview {blend: previs.blend, frame_start: <clip in>, frame_end: <clip out>, samples: 8}` (the builder
   saved 960x540; a range over 24 frames splits across machines by itself). A shot with handles also sends
   `script: cam_<id>.py`, your two lines setting `scene.camera` to `CAM_<id>` and clearing marker bindings. Planned at about 7 s for a 1080p frame at
   16 samples (a design estimate, not measured); log your real seconds per frame from the result.
5. **Look.** Build evidence with the studio kit:
   `sandbox.run {runtime: python, entry: studio_main.py, argv: ["sheets", "contact", "spec.json"]}` with 12
   frames per shot (first, last, every cut and motion peak), then `["sheets", "side-by-side", "spec.json"]` pairing
   each board with the previs frame at the same timecode. Read the sidecar JSON for frame numbers; never estimate a
   frame from a picture.
6. **Adjust one variable per pass** (lens, camera height, an actor mark), rerun steps 3 to 5, and keep the old
   report beside the new one so the change is visible in numbers.
7. **Export.** `camera/` and `depth/` come from step 3. For route B, join the clay frames with
   `ffmpeg.run {args: ["-framerate", "24", "-start_number", "<frame_in>", "-i", "frame_%04d.png", "-c:v", "libsvtav1",
   "-pix_fmt", "yuv420p", "out/ref.mp4"]}`, then `media.transcode {video: "h264", audio: "none", container: "mp4"}` on
   it (the open image needs `enable-openh264`), and check it with `media.probe`: 2 to 15 s, at most 50 MB.

## The gate

Numbers first (`previs/report.json`, all blockers):

| Id | Pass when |
|---|---|
| `previs.names` | Every object has a known prefix and sits in its numbered collection |
| `previs.lens` | Focal length within 1% of the card on every frame; sensor fit horizontal, 36 mm |
| `previs.frame_range` | Frame in and out equal `animatic/cuts.json`, a `CAM_<id>` marker at frame in, the dump covers the clip range exactly |
| `previs.frustum` | Every subject's head box is wholly inside the frame on at least 95% of clip frames |
| `previs.headroom` | Head-to-top gap inside the band for the card's `size` (MCU 5-10%, MS 5-15%; one table in the script) |
| `previs.size` | Median body-box height over frame height inside the band for the card's `size` |
| `previs.overlap` | 0 intersecting triangle pairs at first, middle and last frame, outside declared contacts |
| `previs.ground` | Grounded actors' lowest point within 2 cm of the floor on every frame |
| `previs.camera_clear` | Camera never inside a closed mesh |
| `previs.axis` | Camera on the card's `axis_side` of the scene's line of action, every frame |

Then the kit's `not-slide spec.json` with the card, the receipts and the depth PNGs only: lints and `pixel.depth`.
Send no frames or video: clay is flat grey on purpose, so OCR, rectangles and freezes would fire on blocks; they run
on anchors and shots. Then the vote: 3 voters from 3 model families see the contact sheet, the
side-by-side and the report's numbers, and score 1 to 5: subject readable at thumbnail size; composition matches the
board; screen direction and eyeline continue from the neighbouring shots; horizon level unless the card says Dutch;
plus the ballot's slide question. Pass is 2 of 3 voters with every criterion at 4 or more. Any failed blocker fails
before a vote is read. On fail, the driver retries this stage twice with the fix note, then bounces to the shot card
(`shot-cards`, stage 5) when the card asks for the impossible (a 24 mm lens that cannot hold both actors without distortion, say).

## Rules

- **Camera data is the authority, not pictures.** A generated frame is a picture of a camera move; `camera.json` is
  the move. Downstream checks compare against it, so it must come from the scene, not be hand-written.
- **Timing comes from the animatic.** A previs that runs 3 frames long silently shifts every cut and cue downstream.
- **One move per shot,** the card's `move` value with `move_detail` for distance and time. Two moves make every route harder to follow.
- **Prefer pans and tilts about the lens** when the shot will use a matte: they make no parallax, so nothing tears.
- **Clay stays clay.** No materials, no textures, no final lights here: the vote judges staging, not look.

## Worked example (tutorial 7, shot `S04`, night reveal)

Card: route A, `lens` 35, `move` `push_in`, `axis_side` `B`, `size` `MS`, handles 0, frames 1201-1296 (96 frames,
4.0 s). First pass: the proxy's head left frame at frame 1288 (`previs.frustum` 0.917 < 0.95) because the push
ended 0.6 m from her at a camera height of 1.55 m. Lowering the camera to 1.40 m and ending the push 0.78 m out gave
frustum 1.000, headroom 0.08 (MS band 0.05-0.15), size 1.42 (MS band 1.10-1.80), lens 35.0 on all 96 frames, 0
overlaps. Clay frames took 4 items of 24 frames. Votes on the four criteria plus the slide question: 4/4/5/4/5,
4/5/4/4/5, 3/4/4/4/5: 2 of 3 passed. `camera/S04.json` went to lighting.

## Do not

- Render in EEVEE or Workbench: they are not offered. Cycles at 16 samples or fewer is previs.
- Ask a vision model what the camera does: model readings of camera moves are unreliable; the numbers decide.
- Use Storypencil or a desktop add-on: they assume a GUI. Scene strips and markers in bpy do the same headless.
- Put labels, arrows-as-text or a burned-in shot name in a clay frame.
- Previs a static generated shot: it costs machine time and gates nothing.
