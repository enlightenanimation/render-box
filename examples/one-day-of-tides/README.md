# One Day of Tides

A 26 s film (16:9, 624 frames at 24 fps, 1920x1080, with sound). A small wooden rowing boat lies heeled on a mud bank
in San Francisco Bay at dawn on 24 November 2026, left there by the night's tide. The morning flood comes in across the
flat, reaches the boat and runs round its keel. At 10:06 the water stops rising: the day's high, 2.509 m, leaves the
boat in four centimetres of water, about ten centimetres short of floating it. A ship passes out in the channel. Its
wake runs in across the shallows, lifts the boat at frame 432, and the boat rights itself and slides off the bank. Then
the ebb carries it out with the falling water, and at dusk it is afloat at the edge of the channel.

The film is made twice. Version 1 changes one number in [`world/params.json`](world/params.json): `ships` goes from 1
to 0. No ship passes, no wake comes, and the real tide alone never floats the boat. At dusk it is still lying on the
mud, with the water seventy metres away.

What it teaches:

- **Real data decides.** The water's height on every frame comes from NOAA's six-minute readings at station 9414290
  (San Francisco) for that day, kept in [`world/data/`](world/data/PROVENANCE.md) exactly as they arrived. The sun is
  where it stood over the station at each minute (a standard solar-position formula), so the light, the shadows and
  the three skies follow the real day. [`world/bake.py`](world/bake.py) turns both into one file, `bake.json`, once.
- **A wake as physics, a boat as a rule.** The wake is a crest that runs in at the speed shallow water allows (k times
  the square root of g times the depth) and grows as the water under it gets shallower. The boat floats when the water
  at it reaches 2.605 m; then it rights itself over a second and a quarter, the backwash takes it off the bank, and
  from then on it rides at its draft wherever the water is deep enough. The bake prints the result:
  `afloat at frame 432 ; morning high (606, 2.509) ; water at the boat, best 2.6414 needs 2.605`.
- **One number, every consequence.** [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/one-day-of-tides/world/film.py) draws the water's surface from the bake on every
  frame, the crest, its foam and the dry hole the hull keeps in it. [`world/shots.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/one-day-of-tides/world/shots.py) aims the
  cameras at the boat wherever the bake put it, so in version 1 the last shot finds it still on the bank.
  [`world/mix.py`](world/mix.py) places the horn, the wash, the slap, the creak of the planks as it rights and the change
  of key from what the bake says happened. Nothing is keyed by hand.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     11 shots as first and last frame, the stills of the contact sheet, and the bake's output
  params.json       ships, the film's clock, the ground's profile, the wake, the ship, the boat, the light
  data/             water_level.csv, NOAA's readings for 24 November 2026, and PROVENANCE.md
  bake.py, bake.sh  the day: clock, water level, sun, wake, ship and boat, one run into bake.json
  film.py           the mud flat, the water, the rowing boat built in code, the stones, bucket and marker
  shots.py          the eleven cameras, the mud and water under each shot, the ship, the sun and the three skies
  mix.py            wind, water, mud, birds, the ship's horn and wake, the boat, the music; all read from bake.json
  assets.json       50 files from Poly Haven; samples.json  33 recordings
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | Clock | What it is for |
| --- | --- | --- | --- |
| 1 | 1-96 | 06:50 | Dawn: the boat on the bank, the flat, the water a far line |
| 2 | 97-140 | 07:03 | Close: inside it, the oars on the thwarts, the bucket on the bank |
| 3 | 141-232 | 07:05-08:45 | The flood: hours of water across the flat in four seconds |
| 4 | 233-290 | 08:45-09:30 | Low on the mud: the edge creeps in over the ripples and runs under the lens |
| 5 | 291-330 | 09:30-10:04 | The water reaches the boat and runs round its keel |
| 6 | 331-370 | 10:04-10:06 | The high: the water stands round it, and it does not move |
| 7 | 371-404 | 10:06 | A ship in the channel |
| 8 | 405-428 | 10:06 | Its wake, running in across the shallows to the lens |
| 9 | 429-476 | 10:06 | The lift (frame 432): it rights itself and the backwash takes it off the bank |
| 10 | 477-530 | 10:06-16:40 | The ebb: six and a half hours of water going out |
| 11 | 531-624 | 16:40-16:56 | Dusk, into the low sun, wherever the boat is now |

## Build it

```bash
python3 examples/one-day-of-tides/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film. `--size film` draws all 624 frames at 1920x1080 and 80 samples; on a CPU give each item time with
`--wall 3500`. The driver fetches 133 MB of models, textures and skies and 55 MB of recordings into `out/cache` the
first time and refuses any byte that is not the pinned one. `--plan-only` checks the timeline, the edit and the pins
without an engine. The stages are those of the Chain Reaction: `kit`, `bake`, `frames`, `sound` and `finish` (see
[Smoke and Silk](../smoke-and-silk/README.md#build-it)); the bake reads the NOAA file from `world/data/`.

## The version 1 edit

```diff
- "ships": 1,
+ "ships": 0,
```

The day is baked again without the ship. Up to frame 375 it is the same day, number for number, so shots 1 to 6
(370 frames) are version 0's, the same call and the same bytes. From frame 376 there is no crest: the water at the
boat never goes above the high, 2.509 m, so it never reaches 2.605 m and the boat never floats. Shots 7 to 11 are drawn
again: the channel is empty, nothing runs in, and the cameras that follow the boat find it on the bank. The sound is
made again without the horn, the wash, the slap and the creak, and the music stays in D minor. The driver builds one
frame of each untouched shot from version 1's numbers too and fails unless every object, mesh, light, lens and
material is exactly where version 0 had it.

Try it by hand: give the day one higher reading in `world/data/` (it is a copy; PROVENANCE.md has the original's
sha256) and see the boat float on the tide alone; or make the wake smaller (`wave.amp`) and find the height at which it
stops floating the boat.

## What it does not do

The water is not simulated: its height is the reading, joined by straight lines between the six-minute readings, and
the wake is one crest, a trough and a smaller crest moving on a line, with its speed from the depth. The wake begins
8 m out from the boat, not at the ship, because the real one would take most of a minute to cross the flat. The ship is
a scanned model of a Dutch sailing ship, used as a passing vessel; nothing in the data says which ship passed.
