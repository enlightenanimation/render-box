# Hover Rally

A 26 s film (16:9, 624 frames at 24 fps, 1920x1080, with sound). Two toy hovercraft, 27 cm long, race across a desert
floor at sundown to a pair of chequered flags on top of a dune. The old orange one, number 7, is losing, so it fires its
turbo and catches up. Halfway up the dune its fan coughs and stops. The new blue one, number 1, is about to win alone.
At the top it turns round, comes back down and knocks into the old one from behind. The knock starts its fan again,
and they climb the rest of the dune together and cross the flags side by side.

The film is made twice. Version 1 deletes one word from the race's input log in [`world/params.json`](world/params.json):
the blue craft's `back`. The blue craft does not turn round. It reaches the flags alone, and the orange one stays where
its fan died.

What it teaches:

- **A game decides, the film draws.** [`world/bake.py`](world/bake.py) plays the race as a game in integers only (Q16
  fixed point, ten steps a frame), so every machine plays the same race to the byte. Thrust, drag and the dune's pull
  move each craft; a fan that crawls too slowly up the slope for too long takes in sand and stops; a craft told `back`
  turns, drives down beside the other and bumps it from behind, which starts the other's fan again. The input log is the only thing a person writes: a word at a frame for each craft.
  The game writes every position and every event to `bake.json`, once.
- **One word, every consequence.** [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/hover-rally/world/film.py) turns the game's positions into the craft's motion,
  tilt, skirt and fan. [`world/shots.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/hover-rally/world/shots.py) reads the game's events (`CHOKE`, `BACK`, `BUMP`), so the
  cameras follow the race wherever it goes. [`world/mix.py`](world/mix.py) makes each fan's pitch from the game's fan
  numbers, the sand from its speed, the coughs from its choke and the knock from its bump. Nothing is keyed by hand.
- **Toys at their own scale.** The craft are built in code: a hull, a black rubber skirt, a ducted fan, two lamps for
  eyes, a number on each flank. The ground under each shot is a mesh fine where the lens looks and coarse out to the
  horizon, strewn with scanned stones and succulents. The low sun matches the sky: the script finds the sun in the
  dusk photograph and turns the sky until it sits where the light comes from.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     15 shots as first and last frame, the stills of the contact sheet, and the bake's output
  params.json       the input log, the craft's thrust and drag, the dune, the flags, the sun
  bake.py, bake.sh  the race as a game: integers only, one run into bake.json
  film.py           the ground, the scenery, the two craft and the flags; reads lib.py, bake.json and shots.py
  shots.py          the fifteen cameras, the sand under each shot, the grains and dust the fans throw, the sun and sky
  mix.py            the fans, the turbo, the coughs, the knock and the music; every event read from bake.json
  assets.json       49 files from Poly Haven; samples.json  31 recordings
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | What it is for |
| --- | --- | --- |
| 1 | 1-100 | The start line at sundown, only the wind; the flags far up the dune |
| 2-3 | 101-158 | Both fans wake and the blue craft pulls ahead |
| 4-6 | 159-254 | The orange one, in the other's sand, fires its turbo (frame 196) and catches up |
| 7-8 | 255-326 | Up the face of the dune |
| 9 | 327-350 | Its fan coughs and stops (frame 342); the blue one goes by |
| 10-11 | 351-416 | At the top the blue one turns round (frame 352) and comes back down past it |
| 12 | 417-446 | All sound stops; the bump from behind starts its fan (frame 439) |
| 13-14 | 447-500 | Two fans up the face together, and over the crest (frame 494) |
| 15 | 501-624 | A long, calm look back from the crest |

## Build it

```bash
python3 examples/hover-rally/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film. `--size film` draws all 624 frames at 1920x1080 and 80 samples; on a CPU give each item time with
`--wall 3500`. The driver fetches 65 MB of models and 45 MB of recordings into `out/cache` the first time and refuses
any byte that is not the pinned one. `--plan-only` checks the timeline, the edit and the pins without an engine. The
stages are those of the Chain Reaction: `kit`, `bake`, `frames`, `sound` and `finish` (see
[Smoke and Silk](../smoke-and-silk/README.md#build-it)).

## The version 1 edit

```diff
- "log": {"seven": [[104, "go"], [196, "boost"]], "one": [[100, "go"], [352, "back"]]},
+ "log": {"seven": [[104, "go"], [196, "boost"]], "one": [[100, "go"]]},
```

The game is played again from the new log. Up to frame 351 it is the same race, number for number, so shots 1 to 8
(326 frames) are version 0's, the same call and the same bytes. From frame 352 the blue craft drives on and reaches
the flags at frame 363. Shots 10 to 15 are drawn again from the new positions, and shot 9 too: it ends two frames
before the turn, but a craft's heading is smoothed over the frames around it. The sound is made again without
the knock, and the film is put together again. The driver builds one frame of each untouched shot from version 1's
numbers too and fails unless every object, mesh, light, lens and material is exactly where version 0 had it.

Try it by hand: move the blue craft's `back` a little later, or give the orange one its `boost` sooner, and see what the
game makes of it. Its events are printed in each render's log, `NOTE events [(342, 'seven', 'choke'), ...]`.

## What it does not do

The craft do not fly on simulated air: the game moves each one along the track and across it, and the film lifts it a
few millimetres on its fan. The sand the fans throw is grains on arcs, and the dust is a noise volume behind each
craft, so every machine draws the same sand to the byte.
