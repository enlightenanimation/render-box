# Performance: a person moving with the whole body

You key a dance step and an arm gesture on a jointed figure in Blender, render it as a grey clay clip, and give that
clip and her picture to a video model so she moves on your timing. A take from words alone, and a pose reader, show
what the clay adds.

<img src="media/tut-performance-loop.webp" width="960" alt="Three 6-second parts on a dusk rooftop: a grey jointed figure steps out and sweeps its right arm overhead; a woman in a mustard sweater does the same on the same beat; then the same woman from words alone, her reach coming late">

The film, 18 s with a quiet wind bed: [performance.mp4](https://github.com/enlightenanimation/render-box/releases/download/tutorial-footage-1/performance.mp4).
The loop above shows every frame of it, without sound.

This is one of three tutorials made at the same time by three agents on one box; [Several agents, one
box](several-agents-one-box.md) tells how that went.

## What you need

- Render Box. It runs Blender, ffmpeg and the MediaPipe pose reader.
- An outside model for her picture and the video takes. We used MiniMax (image-01 and H3) through its `mmx` command,
  at about 0.13 USD a second for H3 at 2K, twice that for a take with a reference video.
- Her [waist-up picture](media/tut-her-waist-up.webp). She is invented: an image model drew her from a written
  description, and she is nobody real. [person.json](../examples/common/tutorials/person/person.json) holds the
  descriptions.
- The files in [examples/common/tutorials/performance/](../examples/common/tutorials/performance/) and the roof set
  from [roof-set/](../examples/common/tutorials/roof-set/) (its call is step 1 of [3D previs to
  footage](previs-to-footage.md)). `perform.bpy.py` and `build_set.bpy.py` import Blender's `bpy`, so they are
  GPL-3.0-or-later and live in [render-box-blender](https://github.com/enlightenanimation/render-box-blender);
  `python3 render/blender_files.py examples` puts them beside the others.

**How to send a call.** Each step is one call: an op, its version and its params, shown below. "Files" lists what the
call reads, by name. On your own engine, put those files in a world and send the call as `render.call.v2` with
`world: {id, version}` ([Get Render Box running](first-render.md) shows one). We made the film on the hosted
Superdirector Cloud Render Box, which takes the same op and params and names each file by its storage path. We have
not run these calls on a self-hosted engine.

## Steps

### 1. Make a picture that shows her whole body

A waist-up picture cannot show a step. The image model redraws her standing on the roof, from the waist-up picture
and a description of the framing:

```
mmx image generate --aspect-ratio 16:9 --n 2 --subject-ref type=character,image=her-waist-up.jpg \
  --prompt "$(cat prompt_full_body.txt)"
```

![Her full-body picture](media/tut-performance-1.webp)

Check: hair at y 27 and soles at y 705 of 720: both shoes in the frame.

### 2. Key the step and the gesture on the stand-in

`perform.bpy.py` keys 15 poses over 144 frames at 24 fps and adds a still 35 mm camera 4.7 m away. Frames 1 to 50: a
bounce, the right foot out wide, the left toe tapping in. Frames 58 to 118: the right arm sweeps overhead, the left
opens flat, both float down. Every joint's place on the screen goes to `joints_2d.json`, the truth for step 6.

```json
{"op": "sandbox.run", "opVersion": 1, "params": {"runtime": "bash", "entry": "run_perform.sh"}}
```

Files: `run_perform.sh`, `perform.bpy.py`, `set_set.blend`.

![Six of the keyed poses](media/tut-performance-2.webp)

Check: at frame 31 the ankles are at x 551 and 716 (not crossed); at frame 100 the right wrist is at y 118, inside the
frame.

### 3. Render the performance as a clay clip

`blender.preview` runs the same script and renders 144 frames, in six items of 24; `encode_clay.sh` joins them as
H.264.

```json
{"op": "blender.preview", "opVersion": 2,
 "params": {"blend": "set_set.blend", "script": "perform.bpy.py", "frame_start": 1, "frame_end": 144, "samples": 16}}
{"op": "sandbox.run", "opVersion": 1, "params": {"runtime": "bash", "entry": "encode_clay.sh"}}
```

Files: `set_set.blend`, `perform.bpy.py`; then `encode_clay.sh` and the 144 frames as `frame_0001.png` to
`frame_0144.png`.

![The clay figure at the top of the reach](media/tut-performance-3.webp)

Check: `out/clay.mp4` is 1280x720, 144 frames, 6.000 s; the head is near y 217 and the feet at y 623, so the whole
body is in the shot.

### 4. Make the driven take

The video model gets her full-body picture and the clay clip. The prompt takes only motion, timing and framing from
the clip, not its grey look, and describes the move second by second.

```
mmx video generate --model MiniMax-H3 --reference-image her-full-body.jpg --reference-video clay.mp4 \
  --duration 6 --ratio 16:9 --prompt "$(cat prompt_driven.txt)" --async
```

![Clay on top, the driven take below, at 1.25 s, 3.0 s and 5.4 s](media/tut-performance-4.webp)

Check: her right arm is out at 3.0 s, overhead at 3.5 to 4.0 s and down by 5.0 s, as in the clay.

### 5. Make the words-only take

The same prompt without the lines about the video, and no reference video.

```
mmx video generate --model MiniMax-H3 --reference-image her-full-body.jpg \
  --duration 6 --ratio 16:9 --prompt "$(cat prompt_words.txt)" --async
```

![Clay on top, the words-only take below, at the same three moments](media/tut-performance-5.webp)

Check: at 3.0 s her arms are down; the reach comes at 4.0 to 4.5 s; at 5.4 s her arms are still out.

### 6. Measure which take follows the performance

The pose reader finds her joints in every frame. The script plots each arm's raise (the shoulder's angle between elbow
and hip) and the hips' sideways move. Solid blue is the truth from the keys.

```json
{"op": "sandbox.run", "opVersion": 1,
 "params": {"runtime": "bash", "entry": "measure.sh", "argv": ["clay.mp4", "driven.mp4", "words.mp4"]}}
```

Files: `measure.sh`, `measure.py`, `joints_2d.json`, and the three clips by those names. We also measured the two
retakes below in the same call, by adding them to `argv` and the files.

![Arm raise and sideways step over time](media/tut-performance-6.webp)

Check: the driven right arm follows the truth at r 0.99, a mean gap of 6.5°. Words-only scores 0.53, and fits only
when shifted 12 frames (0.5 s) late. The arm passes 120° at 3.00 s in the keys, 3.08 s driven and 3.71 s words-only.

### 7. Cut the film

`cut.sh` joins 6 s of each clip at 1920x1080, 24 fps, over a bed made in the box: filtered noise like wind and two
low tones. The takes' own sound is dropped.

```json
{"op": "sandbox.run", "opVersion": 1, "params": {"runtime": "bash", "entry": "cut.sh"}}
```

Files: `cut.sh`, `clay.mp4`, `driven.mp4`, `words.mp4`.

![The driven take with her right arm out](media/tut-performance-7.webp)

Check: 18.000 s, 432 frames, H.264 and AAC at 48 kHz, mean volume -24.6 dB.

## What it cost and how long it took

- Render Box: 7 jobs, 0 credits, 1,004 s from queue to finish (keys 58, check frames 268, keys again 63, clay 319,
  encode 121, measure 115, cut 60), 321 s of work.
- MiniMax: about 4.71 USD: four H3 takes (words-only 0.78, driven 1.56, and the two retakes 0.78 and 1.56) and six
  pictures (0.03).
- Time: 66 minutes, with new renders held for 27 of them while the render service restarted.

## What did not work

- The first picture round included a chair: the shoes were cut off and the chairs merged.
- The first keys crossed her legs (a wrong sign); the check frames showed it.
- At 5.2 m the clay figure was small and as grey as the parapet; the camera moved in and a fill light was added.
- Both takes framed her as big as her picture (94% of its height), so her raised fingertips leave the frame for about
  0.8 s. Retakes asking for a smaller framing kept the hand in, but the driven retake ran 0.54 s late (120° at
  3.54 s) and the words-only one 0.38 s early, so the film keeps the first pair. The model keeps the picture's scale,
  not the clip's framing.
- The pose reader fails on the faceless clay: a pose in only 124 of 144 frames, and the arms swapped (it fits the
  swapped truth better, r 0.89 against 0.87). So the takes are compared with the keys. The step curve passes: r 0.999,
  and -0.999 against the mirrored truth.
- The driven take steps half as far as the keys: 0.46 torso lengths against 0.98.
