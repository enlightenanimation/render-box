# The Iris

A 26.7 s film (16:9, 640 frames at 24 fps, 1920x1080, with sound). An old camera stands on a flea-market stall and
wants somebody to look at it. All day people pass. At noon its lens catches the sun and throws a disc of light on the
wall across the street, like a call, and nobody answers. A lost balloon drifts down the street, comes to the light,
and turns to look into the lens: the iris closes. In the evening the picture it took stands beside the camera, and the
balloon has stayed.

The film is made twice. Version 1 changes one number, `close_frame` in [`world/params.json`](world/params.json), from
442 to 462. The iris closes a second too late: the balloon has gone, the picture is an empty street, and the evening
stall is empty.

What it teaches:

- **One mechanism, one number.** `iris(f)` in [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-iris/world/film.py) says how wide the iris is open, in
  millimetres, at film frame `f`, and the blades are posed from it. `CLOSE` is the frame it snaps shut; every shot that
  depends on it reads that name.
- **A frame drawn first and shown later.** The picture the camera takes is frame 701, drawn once from the lens at
  `CLOSE` (`PHOTO`). Shots 14 and 16 show it as an image on a print (the driver's `photo` stage), so the print always
  holds exactly what the lens saw.
- **A consequence that is measured, not told.** `caught()` in [`world/shots.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-iris/world/shots.py) asks where the
  balloon is at `CLOSE`. Only if it is in front of the lens does it stay for the evening.
- **A photoreal market with nothing in the repository.** The camera, the stall, the street and the skies are public
  CC0 files named by address, size and sha256; the iris, the balloon, the people's blur and the light are code.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     16 shots as first and last frame, the photo frame (701) and the stills of the contact sheet
  params.json       close_frame: the frame the iris closes
  film.py           the iris and its blades, the stall, the street, the clock of the sun; reads lib.py and shots.py
  shots.py          what happens in each shot: the people, the balloon, the disc of light, the cameras, the light
  mix.py            a small march, the street, the twelve blades, the click; every event placed by film frame
  assets.json       119 files from Poly Haven; samples.json  75 recordings from VSCO 2 CE
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | What it is for |
| --- | --- | --- |
| 1 | 1-108 | Morning, locked and nearly silent: the camera on the stall, its iris opening for a passer-by |
| 2-4 | 109-180 | Its eye; the street through the lens; people pass and the iris narrows |
| 5-8 | 181-300 | Noon: the sun climbs, the lens throws a disc of light across the street, nobody stops |
| 9 | 301-324 | The iris sinks to a pinhole |
| 10-11 | 325-396 | A lost balloon drifts down the street and comes to the light |
| 12 | 397-432 | Through the lens: it turns and looks in |
| 13 | 433-468 | The iris closes (frame 442) |
| 14 | 469-492 | The picture |
| 15-16 | 493-640 | Evening, one long calm shot: the print beside the camera, and the balloon |

## Build it

```bash
python3 examples/the-iris/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film. `--size film` draws all 640 frames at 1920x1080 and 80 samples: about half an hour on the hosted service's
graphics machines; on a CPU give each item time with `--wall 3500`. The driver fetches 119 MB of models and 94 MB of
recordings into `out/cache` the first time and refuses any byte that is not the pinned one. `--plan-only` checks the
timeline, the edit and the pins without an engine. The stages are those of every film here: `kit`, `photo`, `frames`,
`sound` and `finish` (see [Smoke and Silk](../smoke-and-silk/README.md#build-it)).

## The version 1 edit

```diff
- "close_frame": 442
+ "close_frame": 462
```

Shots 1 to 12 end before the iris closes, so their 432 frames are version 0's, the same call and the same bytes. The
photo, shots 13 to 16, the sound and the finish are made again. The driver builds one frame of each untouched shot
from version 1's numbers too and fails unless every object, mesh, light, lens and material is exactly where version 0
had it.

The music stops at frame 409 and stays stopped until the iris closes, so in version 1 the silence is a second longer.

## What it does not do

The people who pass are cloth and blur at the edge of the frame, never faces. The balloon is moved by a path, not by
the wind.
