# A World from a Seed

A 26 s film (16:9, 624 frames at 24 fps, 1920x1080, with sound). A paved courtyard on a June morning after a night's
rain, a puddle on the flagstones, and by the sunny wall an old dandelion gone to seed. At frame 116 the breeze takes
one seed. The warm air off the wall lifts it to 80 cm, and then it sinks across the courtyard towards the puddle, to
within 2.6 cm of the water. A gust catches it there, lifts it over the edge and puts it down in a joint of soil and moss
between two slabs, at frame 302. Then the days go past: its parachute folds away, two seed leaves open, a rosette of
leaves spreads over the joint, a bud rises and opens yellow to the sun, closes, and opens again white: a new clock. In
the evening the breeze takes its seeds across the courtyard.

The film is made twice. Version 1 changes one number in [`world/params.json`](world/params.json): `gust` goes from 1
to 0. Nothing lifts the seed off the water. It touches the puddle at frame 274 and sticks there; in two days the puddle
dries round it, and it lies on bare stone for the rest of the film. The joint stays empty, nothing grows, and in the
evening no seeds fly.

What it teaches:

- **A flight worked out once.** The seed's velocity on every step is the air's velocity where it is plus a steady fall
  of 0.33 m/s, about what dandelion seeds are measured to do. The air is a steady breeze, a warm updraft off the sunny
  wall that dies away from it, a little turbulence made of sums of sines, and the one gust, `gust` times a fixed puff,
  over frames 266 to 296. [`world/bake.py`](world/bake.py) steps it eight times a frame and decides where it comes down:
  soil in the joint (it can grow), water (it sticks) or bare stone. It prints the result:
  `released 116 ; landed 302 on soil at [3.8202, -1.35728, 0.004] ; highest 0.797 ; closest to the water 0.0265`.
- **The golden angle.** The 128 seeds of a clock stand on a Fibonacci sphere, each turned 137.5 degrees from the last;
  the yellow flower's florets are set out on the same angle. Each seed is built in code: an achene, a beak and a
  parachute of 64 hairs.
- **Growth as a function of the day.** The bake gives every frame a day number and an hour. Every part of the new plant
  (the seed leaves, the rosette, the stalk, the bud, the flower, the clock) is a smooth S-curve of the day, so any frame
  draws alone and the film is drawn in 52 pieces at once. The sun stands where it would on a June day at 48 degrees
  north at that hour, so the shadows sweep and the nights fall in the time-lapse.
- **One number, every consequence.** [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/seed-world/world/film.py) puts the seed where the bake says, and grows the
  plant only if it landed in soil. [`world/shots.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/seed-world/world/shots.py) aims the cameras at the seed wherever it is, so in
  version 1 the cameras of the growing find an empty joint and a seed on dry stone. [`world/mix.py`](world/mix.py)
  plays the gust, the landing and the music from what the bake says happened: version 0 comes home to G major, version 1
  hangs in E minor.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     11 shots as first and last frame, the stills of the contact sheet, and the bake's output
  params.json       gust, the seed, the wind, the puddle, the joint, the days and the hours
  bake.py, bake.sh  the flight: breeze, updraft, turbulence and gust, the landing, the two clocks, one run into bake.json
  film.py           the courtyard, the puddle, the seed and the clocks built in code, the plant that grows
  shots.py          the eleven cameras, the seed and the plant on every frame, the sun and the sky
  mix.py            breeze, town, sparrows, crickets, the gust, the landing, the music; all read from bake.json
  assets.json       45 files from Poly Haven; samples.json  28 recordings
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | Time | What it is for |
| --- | --- | --- | --- |
| 1 | 1-84 | morning | The courtyard after rain: the flagstones, the puddle, the old clock by the wall |
| 2 | 85-132 | morning | Close on the clock: one seed lets go (frame 116) |
| 3 | 133-216 | morning | Following the seed as it drifts, the sun through its hairs |
| 4 | 217-264 | morning | Over the puddle: it sinks towards the water |
| 5 | 265-312 | morning | The gust lifts it and puts it down in the joint (frame 302) |
| 6 | 313-360 | days 0-3 | The days go past at the landing: shadows sweep, the parachute folds away |
| 7 | 361-420 | days 3-9 | It comes up: two seed leaves open, the first true leaves behind them |
| 8 | 421-480 | days 9-25 | From above: the rosette spreads over the joint |
| 9 | 481-540 | days 25-32 | A bud rises and opens yellow to the sun |
| 10 | 541-576 | days 32-36 | It closes, the stalk lengthens, and it opens white: a clock |
| 11 | 577-624 | evening | Low sun: the breeze takes its seeds across the courtyard |

## Build it

```bash
python3 examples/seed-world/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film. `--size film` draws all 624 frames at 1920x1080 and 80 samples; on a CPU give each item time with
`--wall 3500`. The driver fetches 80 MB of models, textures and the sky and 52 MB of recordings into `out/cache` the
first time and refuses any byte that is not the pinned one. `--plan-only` checks the timeline, the edit and the pins
without an engine. The stages are those of the Chain Reaction: `kit`, `bake`, `frames`, `sound` and `finish` (see
[Smoke and Silk](../smoke-and-silk/README.md#build-it)).

## The version 1 edit

```diff
- "gust": 1,
+ "gust": 0,
```

The flight is baked again without the gust. Up to frame 266 the air is the same, number for number, so shots 1 to 4
(264 frames) are version 0's, the same call and the same bytes. From frame 267 nothing lifts the seed: it reaches the
water at frame 274, at (2.559, -1.043), and sticks. Shots 5 to 11 are drawn again: the seed on the water and the
puddle drying round it; the cameras of the growing find the joint empty, and the last shot finds a dry seed on bare
stone. The sound is made
again without the gust and the evening seeds, and the music stays in E minor. The driver builds one frame of each
untouched shot from version 1's numbers too and fails unless every object, mesh, light, lens and material is exactly
where version 0 had it.

Try it by hand: make the gust half as strong (`gust` 0.5) and see where the seed comes down; or move the puddle
(`puddle.x`) and find the place where the seed lands in it with the gust and all.

## What it does not do

The air is not simulated: the breeze, the updraft and the gust are formulas, and the seed is a point that follows them
and falls, with no drag of its own. The plant does not grow from a simulation either: each part follows its own curve
of the day, and the rosette is a scanned dandelion's leaves, scaled up from a centimetre across. The plant's clock and
the light's clock are kept apart: the plant grows for 36 days, while the sun goes round three times in shot 6 and then
only moves from late morning to evening, always on the same June day. The season does not change.
