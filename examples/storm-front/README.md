# Storm Front

A 26 s film (16:9, 624 frames at 24 fps, 1920x1080, with sound). A red barn alone in a field on a summer evening, and
on its cupola an old copper weathercock, green with verdigris, its spindle rusted fast. It has pointed east for years,
whatever the wind did. Out of the south-west a storm front comes over the field. The wind veers and rises; the windsock
by the hedge swings round to it, the grass and the shrubs lean to it, and the cock strains on its rusted spindle. At
frame 291 the gust behind the front beats the rust: the cock breaks free, swings past the wind, comes back and settles,
pointing into the storm. The rain comes, and the lightning, and in the last flash the cock and the windsock far off
agree.

The film is made twice. Version 1 changes one number in [`world/params.json`](world/params.json): `rust` goes from 3
to 5, newton metres of torque the rust can hold. The same gust leans on the vane with up to 4.5 N m and the rust holds.
The cock shudders and stays where it was, pointing east while the windsock and everything else point into the storm,
and the last flash finds it still pointing the wrong way.

What it teaches:

- **Stick and slip, worked out once.** [`world/bake.py`](world/bake.py) steps the wind ten times a frame: a light breeze
  from the south-south-east before the front, veering to the south-west and rising to 10 m/s as it passes at frame
  268, a gust of 7 m/s more behind it, and a little turbulence made of sums of sines. The wind on the cock's tail turns
  it with a torque k v^2 sin(wind - heading). While that torque is below `rust` the vane does not move at all; once it
  is beaten the bond is broken, and the vane swings like a damped pendulum, its damping growing with the wind, until it
  settles into the wind. The bake prints the result:
  `rust 3 N m ; the gust turns it with up to 3.03 N m at frame 291 ; it breaks free at frame 291 and ends at 232 deg,
  the wind from 224 ; thunder at [519.9, 533.0, 581.0]`.
- **Thunder as late as sound is slow.** Each strike has a distance and a bearing. Its flash is drawn on its frame and
  its thunder heard as many frames later as sound takes to cover the distance at 343 m/s: 140 frames for the far strike
  at 2 km, 21 for the near one at 300 m.
- **A field that feels the wind.** [`world/shots.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/storm-front/world/shots.py) grows up to 170,000 blades of grass in front of
  each camera, and every blade leans with the wind where it stands, the gust reaching it later the further downwind it
  is; the windsock fills and turns, and the shrubs bend. The sky blends an evening sky into an overcast one along a
  front that climbs over the field as the film goes on, and darkens as the rain comes.
- **One number, every consequence.** [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/storm-front/world/film.py) builds the barn and the vane, and
  [`world/shots.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/storm-front/world/shots.py) points the vane where the bake says, frame by frame, shaking it while the rust holds
  and the wind leans on it. [`world/mix.py`](world/mix.py) plays the creak of the rust under load, the crack and the
  squealing turn when it gives, and the music from the same bake: version 0 comes home to G major as the cock turns true
  into the storm, version 1 ends on a clash of E, F, B and C.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     9 shots as first and last frame, the stills of the contact sheet, and the bake's output
  params.json       rust, the wind before and after the front, the gust, the vane, the lightning, the rain and the look
  bake.py, bake.sh  the wind, the rust and the vane's swing, the thunder's delay, one run into bake.json
  film.py           the barn, the cupola, the weathercock and its letters, the windsock, the field, the props
  shots.py          the nine cameras, the grass and rain round each, the sky and the front, the lightning, what moves
  mix.py            wind, grass, windsock, birds, the rust, the rain, the thunder, the music; all read from bake.json
  assets.json       44 files from Poly Haven; samples.json  28 recordings
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | What it is for |
| --- | --- | --- |
| 1 | 1-72 | The farm at evening from the north-east, low in the grass; the storm a dark wall low behind the barn |
| 2 | 73-138 | The cock in profile, pointing east as it has for years; the rusted collar on the spindle |
| 3 | 139-210 | The windsock lifts and swings as the wind veers; the front climbs the sky behind it |
| 4 | 211-282 | The gust front runs across the field towards the barn |
| 5 | 283-342 | Close: the cock strains against the rust (version 0: it breaks free at 291 and swings round) |
| 6 | 343-414 | The barn from the south-east as the rain comes; the first strike, 2 km off |
| 7 | 415-486 | From the north-west, low: the barn dark against the storm, lightning beyond it |
| 8 | 487-552 | Down in the wet grass by the barn door, the barrels and the ladder, the cock high above |
| 9 | 553-624 | The last strike lights the cock up close; then back, to the cock and the windsock: they agree, or not |

## Build it

```bash
python3 examples/storm-front/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film. `--size film` draws all 624 frames at 1920x1080 and 80 samples; on a CPU give each item time with
`--wall 3500`. The driver fetches 60 MB of models, textures and the skies and 52 MB of recordings into `out/cache` the
first time and refuses any byte that is not the pinned one. `--plan-only` checks the timeline, the edit and the pins
without an engine. The stages are those of the Chain Reaction: `kit`, `bake`, `frames`, `sound` and `finish` (see
[Smoke and Silk](../smoke-and-silk/README.md#build-it)).

## The version 1 edit

```diff
- "rust": 3,
+ "rust": 5,
```

The wind is baked again against stronger rust. Until the gust beats the old rust at frame 291 nothing differs: the
wind is the same and the vane has not moved, so shots 1 to 4 (282 frames) are version 0's, the same call and the same
bytes. From there the vane stays held: the torque peaks at 4.52 N m at frame 306, under the new 5, and the cock never
turns. Shots 5 to 9 are drawn again, the cock shuddering and pointing east through the rain and the lightning. The
sound is made again without the crack and the turn, and the music never comes home. The driver builds one frame of
each untouched shot from version 1's numbers too and fails unless every object, mesh, light, lens and material is
exactly where version 0 had it.

Try it by hand: find the rust at which the gust only just beats it, or make the gust later (`wind.gust_after`) and see
the cock break free in the rain instead.

## What it does not do

The wind is not simulated: it is a formula of the frame, the same everywhere in the field but for the delay as it
crosses. The rust is one threshold, not a material that wears; once broken it stays broken. The grass blades lean but
do not touch each other, the rain is streaks round each camera, and the lightning lights the scene for a few frames
without striking anything.
