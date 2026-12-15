# previs.render

Render Box operation · `op:previs.render`

Lit previs from a small scene text (render.previs_scene.v1, worker/previs.py's docstring): set pieces (plane, box, cylinder, sphere, card), figures (human.build's .blend, keyed by marks and facing, with body curve layers {bone, ch, f,...

- Source: ops.py (OPS['previs.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: blocking render, previs.render, previsualization, 动态预演

## Guidance

Lit previs from a small scene text (render.previs_scene.v1, worker/previs.py's docstring): set pieces (plane, box, cylinder, sphere, card), figures (human.build's .blend, keyed by marks and facing, with body curve layers {bone, ch, f, v} and a face (face-layers' face_track.json keyed onto its 52 ARKit shape keys); a 1.7 m proxy without one), an optional physics trace (physics.run's rows.npz driving set pieces by their free joints), lights (sun, area, point, spot in watts and kelvin), and shots, each a camera in lens language: focal_mm, sensor_mm, f_stop, focus_m or focus_on, shutter_deg, position keys looking at points (the height is z), lens and focus keys, a seeded shake. Every file the scene names is one of the call's inputs. tier clay (grey, Cycles 8 samples, the default), fast (EEVEE; a machine whose EEVEE cannot start fails EEVEE_UNAVAILABLE) or lit (Cycles with OpenImageDenoise, 24 samples unless samples says). render keys (each shot's first, middle and last frame, the default), all or none, plus frames (more frame numbers, a storyboard panel's); at most 64 frames a call, else RENDER_LIMIT. Every frame of every shot is read back from Blender whether rendered or not. Writes out/frames/<shot>_<frame>.png, out/dump.json (render.previs_dump.v1: each frame's camera, and each subject's boxes, eyes, head, facing, speed and distance), out/previs.blend and out/metrics.json, the run record's score: P01 lens within 1%, P02 subjects in frame, P03 headroom for the shot's size, P05 camera on its side of the line of action within a shot and across cuts, P06 eyelines (a look runs toward its target, a reverse shot runs the other way), P07 exposure range of each rendered frame, P08 motion blur equal to the shutter, P09 figures on the floor, P10 camera outside the set, P14 screen direction across cuts, and warnings P04 rule of thirds, P11 focus blur over 1 px, P12 camera jerk, P13 blur streak. Feed its frames and dump to board.from_previs. Thresholds are design figures, not yet calibrated. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for lit previs from a small scene text. Not for final frames: use blender.render.

## Choice

- Best for: lit previs from a small scene text
- Not for: final frames
- Instead: `blender.render`
- Costs: cpu on cpu, start 45.0 s, 940 s per call (measured)
- Limits: at most 64 frames a call, else RENDER_LIMIT; wall 1800 s
- Evidence (best_for, row): ops.py OPS['previs.render'] guidance
- Evidence (costs, farm): live 12-10, film 3 on 16 vCPU (the 3XL class): lit calls of four shots, every frame rendered (60 a shot at 960x540, Cycles 24 samples with OpenImageDenoise), to
- Evidence (limits, row): ops.py OPS['previs.render'] params and guidance
- Evidence (instead, row): ops.py OPS['blender.render'] guidance
- Empty for want of evidence: model, practitioner_link

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row previs.render: its guidance names Blender
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row previs.render: its guidance names boxes

## Linked from

- [Cut several camera shots over one shared blocking timeline](../method/cut-several-camera-shots-over-one-shared-blocking-timeline.md) (`method:cut-several-camera-shots-over-one-shared-blocking-timeline`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-layout](../skill/render-studio-layout.md) (`skill:render-studio-layout`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [render-studio-shot-cards](../skill/render-studio-shot-cards.md) (`skill:render-studio-shot-cards`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenCV camera calibration and 3D reconstruction](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html) · Reviewed 2026-12-12 · For previs.render, independently project surveyed marks using known camera intrinsics, extrinsics and the declared lens model.
  **Limit** · Confirm coordinate axes, image crop and pixel origin first. Fitting a camera to the scoring marks would hide framing errors.
