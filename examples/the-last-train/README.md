# The Last Train

A 26 s film (16:9, 624 frames at 24 fps, 1920x1080, with sound). A small platform under an old station roof on a rainy
night, a minute before midnight. A street rat shelters under a bench with a bit of bun; it wants out of the rain. At
frame 40 it comes out and goes to the edge of the platform, to the place where the paint is worn, where the doors always
stop. Far down the line a headlamp grows. The last train comes in at 8 m/s, passes the braking board at frame 110 and
brakes on the wet rails. It stops at frame 291 with its rear door right in front of the rat. The doors open at frame
310, warm light falls on the wet concrete, and the rat jumps the gap and is aboard at frame 325. The doors close; the
train pulls away at frame 466, and the rat rides home dry on the carriage floor.

The film is made twice. Version 1 changes one number in [`world/params.json`](world/params.json): `grip` goes from 0.12
to 0.09, a wet rail with leaves on it. The train comes in at the same speed and brakes at the same board, but slides
on 10 m further and stops at frame 352 with its nearest door far down the platform. The rat runs for it. The doors
open at 371 and start to close at 479; the rat gets there at frame 508, too late. The train leaves without it, and at
midnight, frame 600, the platform lamps go out over the rat alone in the rain.

What it teaches:

- **A stop worked out once.** [`world/bake.py`](world/bake.py) gives the train its run: 8 m/s to the braking board,
  then a steady deceleration of 0.9 x grip x g (wheels on a wet rail brake on what the rail gives them), capped at
  1.3 m/s2. The distance to stop is v squared over twice that: 30.2 m at grip 0.12, 40.3 m at 0.09. From where the
  train stops it works out where each door is, when the doors open and close (a dwell of 4.5 s), and what the rat
  does: it reacts in 0.6 s, runs at 1.9 m/s, and jumps if it gets there while the doors are open. It prints the
  result: `grip 0.12 ; decel 1.059 m/s2 ; stops 30.2 m after the board, front at -16.0 ; nearest door -0.0 m, the
  rat at 0.0 ; doors open 310 close 418 ; the rat gets in at frame 325`.
- **A rat that acts.** [`world/mouse.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-last-train/world/mouse.py) takes a scanned rat, gives it a body that bends, fur and
  whiskers, and legs that step: each paw is set down at one spot on the ground and lifted again in time with the
  distance the body covers, so its feet do not slide. Its jump keeps legs posed by hand.
- **A station built in code round a few scans.** [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-last-train/world/film.py) builds the platform, its yellow edge
  and worn door marks, the puddles, the rails and sleepers on gravel, the train (its body, lit windows, sliding doors,
  wheels and lamps) and the rain round each camera; the bench, the lamp, the bin, the fence, the bun and the rat are
  Poly Haven scans.
- **One number, every consequence.** [`world/shots.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-last-train/world/shots.py) aims every camera from shot 3 on at the train,
  its door and the rat wherever the bake put them, so version 1's cameras find the door far away and the rat running.
  [`world/mix.py`](world/mix.py) plays the brakes, the doors, the rat and the music from the same bake: version 0
  comes home to D major as the train pulls away, version 1 never does: it falls to B minor as the train goes without
  the rat, and ends on a low cello as the lamps go out.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     9 shots as first and last frame, the stills of the contact sheet, and the bake's output
  params.json       grip, the train, the dwell, the rat, the lamps and the look
  bake.py, bake.sh  the train's run and stop, its doors, the rat's run or jump, one run into bake.json
  film.py           the station, the rails, the train and the rain built in code
  mouse.py          the rat: body, fur, whiskers and legs that step with the ground it covers
  shots.py          the nine cameras, the rat on every frame, the rain round each camera, the lamps and the sky
  mix.py            rain, the town, the rails, the brakes, the doors, the rat, the music; all read from bake.json
  assets.json       57 files from Poly Haven; samples.json  28 recordings
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | What it is for |
| --- | --- | --- |
| 1 | 1-60 | The platform in the rain; the rat under the bench; far down the line, a headlamp |
| 2 | 61-110 | Down at the rat as it comes to the edge, the train's lamps growing behind it |
| 3 | 111-192 | Beyond the line, low on the rails: the train brakes in on the wet steel |
| 4 | 193-264 | Behind the rat as the carriage slides past it, slowing |
| 5 | 265-336 | The doors: does one stop in front of it? (version 0: it stops at 291, opens at 310, the rat is in at 325) |
| 6 | 337-396 | Version 0: inside, the rat on the floor, the rain on the platform. Version 1: the door far down the platform |
| 7 | 397-468 | Version 0: the doors close on the warm carriage. Version 1: alongside the rat as it runs |
| 8 | 469-540 | Version 0: the train pulls away from the empty place on the edge. Version 1: the doors close as it comes |
| 9 | 541-624 | Version 0: riding home on the carriage floor. Version 1: alone on the platform as the lamps go out |

## Build it

```bash
python3 examples/the-last-train/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film. `--size film` draws all 624 frames at 1920x1080 and 80 samples; on a CPU give each item time with
`--wall 3500`. The driver fetches 60 MB of models, textures and the sky and 52 MB of recordings into `out/cache` the
first time and refuses any byte that is not the pinned one. `--plan-only` checks the timeline, the edit and the pins
without an engine. The stages are those of the Chain Reaction: `kit`, `bake`, `frames`, `sound` and `finish` (see
[Smoke and Silk](../smoke-and-silk/README.md#build-it)).

## The version 1 edit

```diff
- "grip": 0.12,
+ "grip": 0.09,
```

The run is baked again with less grip. Up to the braking board at frame 110 nothing depends on it, so shots 1 and 2
(110 frames) are version 0's, the same call and the same bytes. From frame 111 the train brakes more gently: it stops
40.3 m after the board instead of 30.2, with its nearest door 10.1 m past the rat. Shots 3 to 9 are drawn again: the
train sliding on past, the rat's run, the doors closing in front of it, the train leaving and the lamps going out. The
sound is made again from the new bake, and the music does not come home. The driver builds one frame of each untouched
shot from version 1's numbers too and fails unless every object, mesh, light, lens and material is exactly where
version 0 had it.

Try it by hand: find the grip at which the rat just makes it (it needs the doors open when it gets there), or make the
rat quicker (`rat.speed`) and see how much grip it can spare.

## What it does not do

The train is not simulated: its braking is one constant deceleration from the board to the stop, with no wheel slip,
no driver and no signal. The rat follows a path the bake lays down rather than deciding anything, and its steps are
set by the ground it covers, not chosen. The rain is streaks falling round each camera and puddles that shiver, not a
weather simulation, and nothing gets wetter or drier as the film goes on.
