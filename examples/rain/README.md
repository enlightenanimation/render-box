# Rain

A 25 s film (16:9, 600 frames at 24 fps, 1920x1080, with sound). A rubber duck sits in a dry gutter at white noon and
wants rain. The storm comes, the gutter fills, and the water it wanted carries it along the kerb towards the black
mouth of a drain. At the mouth all sound stops. Two yellow boots come down between the duck and the drain, the water
explodes around them, and the duck is thrown back up the gutter. The sun comes out; a second duck floats in beside it.

The film is made twice. Version 1 changes one number, `boots` in [`world/params.json`](world/params.json), from 400
to 410. The boots land ten frames later, the duck is already through the mouth, and the last shot has one duck in it.

What it teaches:

- **One frame number decides the ending.** `BOOT_F` in [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/rain/world/film.py) is the frame the boots land.
  `LATE = BOOT_F - 400` says how late they are and `SAVED = LATE <= 3` says whether the duck is still at the mouth.
  Every consequence reads those three names: the duck's path, the splash, the rings, the bump in shot 12 and who is in
  the last shot. [`world/mix.py`](world/mix.py) reads the same number, so the slam, the silence and the bumps move with it.
- **Water as code.** The gutter is a height field with a flow, a rain of impacts that each send out a ring (`IMP`),
  and a level that rises shot by shot. The splash in shot 11 is a crown sheet (`CrownSheet`) torn into jets and drops
  (`crown_speeds`, `slam_drops`) that fly on ballistic paths, run a little slower than life (`SLOW`) and are drawn with
  a long shutter.
- **A photoreal street with nothing in the repository.** The duck, the boots, the stones and the skies are public
  files named by address, size and sha256; the water, the rain and the splash are code.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     14 shots as first and last frame, and the stills of the contact sheet
  params.json       boots: the frame the boots land
  film.py           the whole film in one script: the street, the duck, the water, the splash, the cameras, the light
  mix.py            the rain, the drain, the slam, the bumps and the piano; every event placed by film frame
  assets.json       36 files from Poly Haven; samples.json  15 recordings
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | What it is for |
| --- | --- | --- |
| 1 | 1-108 | White noon, locked and nearly silent: the duck looks at a drop that dries. The light goes |
| 2 | 109-132 | Cut to slate blue on the first big sound: a drop breaks on its head, slowed |
| 3-4 | 133-204 | Rain; the gutter fills and the duck floats |
| 5-7 | 205-300 | Carried along the kerb; the black mouth ahead; its face, spinning |
| 8-9 | 301-372 | From inside the drain it comes. At the mouth all sound stops |
| 10-11 | 373-420 | Two boots come down between it and us and land (frame 400) |
| 12-13 | 421-492 | Quiet. It bumps a boot (frame 451). Sun on gold water |
| 14 | 493-600 | Gold, one long calm shot: a second duck floats in |

## Build it

```bash
python3 examples/rain/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film. `--size film` draws all 600 frames at 1920x1080 and 80 samples: about half an hour on the hosted service's
graphics machines; on a CPU give each item time with `--wall 3500`. The driver fetches 21 MB of models and 5 MB of
recordings into `out/cache` the first time and refuses any byte that is not the pinned one. `--plan-only` checks the
timeline, the edit and the pins without an engine. The stages are those of every film here: `kit`, `frames`, `sound`
and `finish` (see [Smoke and Silk](../smoke-and-silk/README.md#build-it)).

## The version 1 edit

```diff
- "boots": 400
+ "boots": 410
```

Shots 1 to 9 end before the boots appear, so their 372 frames are version 0's, the same call and the same bytes. Shots
10 to 14 are drawn again, the sound is made again, and the film is put together again. The driver builds one frame of
each untouched shot from version 1's numbers too and fails unless every object, mesh, light, lens and material is
exactly where version 0 had it.

Try it by hand: `"boots": 403` is the last frame that still saves the duck, and `"boots": 404` loses it.

## What it does not do

The water is not simulated: the gutter is a height field and the splash a shaped sheet with ballistic drops, so every
machine draws the same water to the byte. The boots are seen only from the knee down.
