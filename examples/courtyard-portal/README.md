# A Door Opens in the Courtyard

A 26.7 s film (16:9, 640 frames at 24 fps, 1920x1080, with sound). A stone cat sits on a snowy step in a winter
courtyard and wants the warm light it can see nowhere. An old door in the wall opens on summer: sunlight crosses the
snow, and a butterfly comes through and settles on its ear. Then the door swings shut and the light goes. A shadow
pushes a bowl of milk into the door's path; the door meets the bowl and stops ajar. Snow slides off the
cat's head. The step is empty, paw prints lead to the door, and when it opens again the cat sits in the sun by its milk.

The film is made twice. Version 1 changes one number, `door_x` in [`world/params.json`](world/params.json), from 0.0
to 1.15, and moves the door 1.15 m along the wall. Now the column stands between the opening and the cat: the light
never reaches it, the butterfly settles on the bowl instead, the cat never moves and the door does not open again.

What it teaches:

- **One number that moves a whole set.** `DX` in [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/courtyard-portal/world/film.py) places the door, its arch, its
  jambs, the bowl, the garden behind it and the cameras that look at them. Every shot is drawn again in version 1.
- **A consequence that is measured, not told.** `REACHED` is geometry, not a flag: it asks whether the column keeps
  the light that comes through the opening off the cat. The butterfly's path, the paw prints, the last opening of the
  door and the cat's place in the last shot all read it.
- **Two worlds in one frame.** The garden behind the wall has its own sun and its own light, linked only to it, so
  summer can stand in a winter doorway. `leaf(f)` swings the one leaf that moves, and `STOP` is computed from where
  the leaf meets the bowl.
- **A photoreal courtyard with nothing in the repository.** The door, the stones, the plants and the skies are public
  CC0 files named by address, size and sha256; the snow, the milk, the butterfly and the light are code.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     15 shots as first and last frame, and the stills of the contact sheet
  params.json       door_x, and where the cat, the column and the bowl stand
  film.py           the courtyard, the snow, the wall, the door and the garden behind it; reads lib.py and shots.py
  shots.py          what happens in each shot: the cat, its snow, the butterfly, the bowl, the shadow, the cameras, the light
  mix.py            winter's wind and harp, summer's music through the door; every event placed by film frame
  assets.json       90 files from Poly Haven; samples.json  59 recordings from VSCO 2 CE
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | What it is for |
| --- | --- | --- |
| 1 | 1-105 | Winter dusk, locked and nearly silent: the stone cat on its step |
| 2-4 | 106-210 | The door opens on summer; the light on its face; the garden through the door |
| 5-7 | 211-300 | The light crosses the snow to its paws; a butterfly settles on its ear |
| 8-9 | 301-360 | The butterfly leaves; the door begins to close |
| 10 | 361-390 | A shadow pushes the bowl into the door's path. The light goes; all sound stops |
| 11-12 | 391-456 | The door meets the bowl and stops (frame 412); the milk shivers |
| 13 | 457-486 | Snow slides off its head |
| 14 | 487-516 | The step is empty; paw prints lead to the door |
| 15 | 517-640 | The door opens again, one long calm shot: the cat in the sun by its milk |

## Build it

```bash
python3 examples/courtyard-portal/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film. `--size film` draws all 640 frames at 1920x1080 and 80 samples: about half an hour on the hosted service's
graphics machines; on a CPU give each item time with `--wall 3500`. The driver fetches 105 MB of models and 89 MB of
recordings into `out/cache` the first time and refuses any byte that is not the pinned one. `--plan-only` checks the
timeline, the edit and the pins without an engine. The stages are those of every film here: `kit`, `frames`, `sound`
and `finish` (see [Smoke and Silk](../smoke-and-silk/README.md#build-it)).

## The version 1 edit

```diff
- "door_x": 0.0,
+ "door_x": 1.15,
```

The door is in every shot, so all 640 frames are drawn again, the sound is made again and the film is put together
again. Only `params.json` differs between the two worlds.

Try it by hand: move the column instead (`"column"`) and watch `REACHED` decide the ending again.

## What it does not do

The cat is stone and never walks on screen: between shot 13 and shot 15 only its prints move. The snow does not melt;
the light that warms it is a colour, not a simulation.
