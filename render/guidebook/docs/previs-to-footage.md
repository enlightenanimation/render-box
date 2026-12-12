# 3D previs to footage: the routes

You block a 6-second shot on a 3D roof, with the camera move and the timing written as numbers, then make footage
from it three ways. You learn to measure each route against the plan, so you know which one kept your camera and
your timing.

<img src="media/tut-previs-loop.webp" width="960" alt="Six seconds of four small pictures (grey clay previs, route A in Blender colour, route C, route B), then route B full frame: a woman in a mustard sweater walks across a dusk rooftop to a wooden chair and sits">

The film, 12 s with sound: [previs-to-footage.mp4](https://github.com/enlightenanimation/render-box/releases/download/tutorial-footage-1/previs-to-footage.mp4).
The loop above shows every frame of it, without sound.

This is one of three tutorials made at the same time by three agents on one box; [Several agents, one
box](several-agents-one-box.md) tells how that went.

## What you need

- Render Box. It renders Blender scenes and runs scripts on its machines. It does not make video from a prompt.
- An outside video model for routes B and C. We used MiniMax H3 through its `mmx` command, at about 0.13 USD a
  second at 2K.
- Two pictures of the woman ([waist up](media/tut-her-waist-up.webp), [full body](media/tut-her-full-body.webp)).
  She is invented: MiniMax image-01 drew her from a written description, and she is nobody real.
  [person.json](../examples/common/tutorials/person/person.json) holds the descriptions.
- The files in [examples/common/tutorials/previs-to-footage/](../examples/common/tutorials/previs-to-footage/) and
  [roof-set/](../examples/common/tutorials/roof-set/). The three `.bpy.py` scripts import Blender's `bpy`, so they
  are GPL-3.0-or-later and live in [render-box-blender](https://github.com/enlightenanimation/render-box-blender);
  `python3 render/blender_files.py examples` puts them beside the others.

**How to send a call.** Each step is one call: an op, its version and its params, shown below. "Files" lists what the
call reads, by name: files from the folders above, or outputs of an earlier step. On your own engine, put those
files in a world and send the call as `render.call.v2` with `world: {id, version}` ([Get Render Box
running](first-render.md) shows one). We made the film on the hosted Superdirector Cloud Render Box, which takes
the same op and params and names each file by its storage path. We have not run these calls on a self-hosted engine.

## Steps

### 1. Build the roof and write the shot as numbers

The roof set comes first: a slab, a parapet, a stair hut, a chair, a 1.7 m jointed stand-in and camera `CAM_S01`.

```json
{"op": "sandbox.run", "opVersion": 1, "params": {"runtime": "bash", "entry": "run.sh", "argv": ["set"]}}
```

Files: `run.sh`, `build_set.bpy.py`. Output: `out/set_set.blend`.

`shot.json` is the plan: 144 frames at 24 fps, a 35 mm lens. The camera eases from (-0.4, -5.2, 1.5) to
(0.27, -1.76, 1.29). She walks 2.86 m to the chair by frame 74, turns, and is seated by frame 120.
`previs_shot.bpy.py` keys her on every frame, saves `previs.blend` and writes `camera.json`: each frame's camera
and her box in the frame.

```json
{"op": "sandbox.run", "opVersion": 1, "params": {"runtime": "bash", "entry": "previs.sh", "argv": []}}
```

Files: `previs.sh`, `previs_shot.bpy.py`, `shot.json`, `set_set.blend`.

![Plan from above: the camera's path in blue, hers in yellow](media/tut-previs-1.webp)

Check `camera.json`: the camera travels 3.515 m, her head is in the frame on 144 of 144 frames, and her box's centre
moves from x 0.81 to 0.44 (a share of the frame's width).

### 2. Render the clay previs

```json
{"op": "blender.preview", "opVersion": 2,
 "params": {"blend": "previs.blend", "frame_start": 1, "frame_end": 144, "samples": 8}}
```

Files: `previs.blend`. The box splits the range into six items of 24 frames. Then join them:

```json
{"op": "sandbox.run", "opVersion": 1, "params": {"runtime": "bash", "entry": "encode.sh", "argv": ["clay"]}}
```

Files: `encode.sh` and the 144 frames as `frames/frame_0001.png` to `frames/frame_0144.png`.

![Clay previs, frames 1, 72 and 144](media/tut-previs-2.webp)

Check: `out/clay.mp4` has 144 frames and lasts 6.000 s.

### 3. Route A: light and colour it in Blender

```json
{"op": "blender.render", "opVersion": 3,
 "params": {"blend": "previs.blend", "script": "look_a.bpy.py", "frame_start": 1, "frame_end": 144,
            "samples": 32, "denoise": true}}
```

Files: `previs.blend`, `look_a.bpy.py`; then `encode.sh` with `argv: ["route_a"]` as in step 2.
`look_a.bpy.py` only paints: concrete, wood, a mustard sweater, jeans, white sneakers, a warm low sun, a dusk sky.
Nothing moves.

![Route A, frames 1, 72 and 144](media/tut-previs-3.webp)

Check: her box centre is within 0.003 of the previs on all 9 sample frames of step 6. The camera is the same, so
this also shows how exact the detector is.

### 4. Route C: previs end frames become the first and last frames

Two takes. (a) Repainted: `mmx image generate --subject-ref type=character,image=her-waist-up.jpg` redraws frames
1 and 144 from a description of each (`route_c_frame_1.txt`, `route_c_frame_2.txt`). (b) The clay frames as they are.

```
mmx video generate --model MiniMax-H3 --image first.jpg --last-frame last.jpg --duration 6 --ratio 16:9 \
  --prompt "$(cat route_c_repainted.txt)" --async     # (b): clay frames 1 and 144, route_c_clay_ends.txt
```

![Route C: repainted ends on top, clay ends below](media/tut-previs-4.webp)

Check the end frames against the previs. Repainted: her centre is off by 0.079 at the start and 0.064 at the end,
and she is 1.39 times too tall. Clay ends: within 0.002.

### 5. Route B: the clay clip drives the video model

```
mmx video generate --model MiniMax-H3 --reference-image her-waist-up.jpg --reference-image her-full-body.jpg \
  --reference-video clay.mp4 --duration 6 --ratio 16:9 --prompt "$(cat route_b.txt)" --async
```

The prompt takes the camera, the timing and her path from `<Video 1>`, and her look from the pictures.

![Route B: first, middle and last frames](media/tut-previs-5.webp)

Check: her centre is within 0.003 of the previs at the first frame, 0.009 at the last, and 0.034 at worst mid-walk.

### 6. Measure every route against the previs

`conform.py` maps each clip to exactly 144 frames, keeping the first and the last, and saves 9 sample frames.
`image.detect` boxes her and the chair. `measure.py` compares them with `camera.json`.

```json
{"op": "sandbox.run", "opVersion": 1, "params": {"runtime": "bash", "entry": "conform.sh",
 "argv": ["clay=clay.mp4", "a=route_a.mp4", "c=route_c_raw.mp4", "cclay=route_cclay_raw.mp4", "b=route_b_raw.mp4"]}}
{"op": "image.detect", "opVersion": 1, "params": {"labels": ["a person", "a mannequin", "a chair"]},
 "items": [{"image": "clay_f000.jpg"}, {"image": "clay_f018.jpg"}, "... one item per sample, 45 in all"]}
{"op": "sandbox.run", "opVersion": 1, "params": {"runtime": "bash", "entry": "measure.sh", "argv": []}}
```

Files: `conform.sh`, `conform.py` and the five clips; then the 45 samples from `out/samples/`; then `measure.sh`,
`measure.py`, `camera.json` and each item's `detections.json` as `det/d0.json` to `det/d44.json` (the sample's
name inside each file tells `measure.py` which route and frame it is).

Centre error is a share of the frame's width (0.01 is 13 pixels). Chair growth is the chair's last width over its
first: how far the camera pushed in.

| Route | Found | Centre error, mean (first / last) | Chair growth (plan 1.65) |
| --- | --- | --- | --- |
| Clay (detector check) | 7 of 9 | 0.002 (0.002 / none) | 1.62 |
| A | 9 of 9 | 0.001 (0.003 / 0.001) | 1.68 |
| C, repainted ends | 9 of 9 | 0.060 (0.079 / 0.064) | 1.50 |
| C, clay ends | 6 of 9 | 0.034 (0.002 / none) | 1.92 |
| B | 9 of 9 | 0.010 (0.003 / 0.009) | 1.57 |

![Her place across the frame and the chair's width over time, against the plan in black](media/tut-previs-6.webp)

Check: route B is the only route that shows her and stays within 0.035 of the plan.

### 7. Assemble the film

```json
{"op": "sandbox.run", "opVersion": 1,
 "params": {"runtime": "bash", "entry": "assemble.sh", "argv": ["route_b_raw.mp4", "0.91139", "audio_b.wav"]}}
```

Files: `assemble.sh`, the four `conf_*.mp4` from step 6, `route_b_raw.mp4` and `audio_b.wav`. Six seconds of a 2x2
grid (clay, A; C, B), then route B full frame, slowed from 6.58 s to 6 s.

![The four routes side by side](media/tut-previs-7.webp)

Check: 288 frames at 24 fps, 12.000 s, 1920x1080, AAC sound. The sound is route B's own quiet H3 sound, under both
halves.

## What it cost and how long it took

Render Box was free (0 credits). Times are from start to finish.

| Step | Jobs | Time | USD |
| --- | --- | --- | --- |
| 1 Previs (box) | 2 | 71 s, 63 s | 0 |
| 2 Clay and encode (box) | 2 | 398 s, 62 s | 0 |
| 3 Route A and encode (box) | 2 | 421 s, 59 s | 0 |
| 4 Route C (MiniMax: 4 pictures, two 6 s takes) | 4 | 8 min, 5 min | 1.58 |
| 5 Route B (MiniMax: a 6 s take with a 6 s reference video) | 1 | 8 min | 1.56 |
| 6 Measure (box) | 4 | 71 s, 78 s, 275 s, 60 s | 0 |
| 7 Assemble (box) | 2 | 53 s, 50 s | 0 |

In all: 12 Render Box jobs and about 3.14 USD of MiniMax. A take with a reference video is priced as twice its
seconds. Building the roof set took one more job of 8 s.

## What did not work

- Route C with repainted ends failed. The two ends are drawn separately, so they show two different roofs. H3 changes
  the set mid-shot, and she walks toward the camera instead of to the chair: up to 0.10 off.
- Route C with clay ends hits both ends but drifts mid-walk (0.09) and pushes in too far (1.92). It also stays grey.
- H3 returned 6.58 s (158 frames) for each 6 s request, so every clip needs the conform step.
- The detector does not call the clay stand-in "a person": ask for "a mannequin" too. Its chair boxes are about a
  quarter wider than the true chair, so compare growth, not width.
- Blender jobs spent most of their time waiting for a machine: 398 s for 148 s of work. A service restart held new
  jobs for 27 minutes.
- The first plan cut off the camera's start; a wider top view fixed it. The first film was one frame short; padding
  each half fixed it.
