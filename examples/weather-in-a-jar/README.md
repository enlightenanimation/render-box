# Weather in a Jar

A 25 s film (16:9, 600 frames at 24 fps, 1920x1080, with sound). A mouse on a hot windowsill wants a drink, and its
dish is dry. The only water in the house is a small storm shut in a jam jar. The mouse runs to the jar and pushes at
the glass, gives up, and sits down with its back to it. In the quiet the storm leans towards it, a crack runs up the
glass, and the jar breaks. The storm drifts out through the hole and rains into the dish, and the mouse drinks.

The film is made twice. Version 1 changes one number, `crack_deg` in [`world/params.json`](world/params.json), from
200 to 80. The crack faces the open window instead of the dish, so the storm leaves through the window and rains on
the garden, and the dish stays dry.

What it teaches:

- **One angle decides where the rain falls.** `CRACK` in [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/weather-in-a-jar/world/film.py) is the way the crack faces
  and `CD` is that direction. `WET = S_D > 0 and OFF < DR * 1.6` asks, with plain geometry, whether the storm's way
  out passes over the dish. The storm's path (`cloud_at`), where each drop lands (`drop_at`), the water in the dish,
  the puddle on the sill and where the mouse looks all read those names. [`world/mix.py`](world/mix.py) reads the same
  number, so the drips in the dish or the rain outside follow it.
- **A storm as code.** The cloud is a volume whose density is noise shaped into a ball (`cloudm`), with a light inside
  it for the flashes, a low glow between them, and a bolt on the strongest ones. In the jar it is thinner, so the sun
  shows through it. The rain is drops placed frame by frame from its underside.
- **An animal that acts.** The mouse starts from a scanned rat, made small and round, with fur as hair curves.
  [`world/shots.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/weather-in-a-jar/world/shots.py) gives its pose for every frame in degrees and millimetres: where it stands, which
  way it faces, how far it reaches up the glass, its ears, its nose and its breath. Its paws step with the ground it
  covers: each one is set down at a spot and lifted again as the body moves on, so its feet do not slide.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     14 shots as first and last frame, and the stills of the contact sheet
  params.json       crack_deg: the way the crack in the glass faces
  film.py           the sill, the jar, the storm, the rain, the crack and the shard; reads lib.py, mouse.py and shots.py
  mouse.py          the mouse: a rat's model made small, fur, whiskers, legs that step, and a body that can act
  shots.py          who does what in each shot, the cameras and the light
  mix.py            the storm, the hush, the crack, the break and the pizzicato; every event placed by film frame
  assets.json       37 files from Poly Haven; samples.json  44 recordings
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | What it is for |
| --- | --- | --- |
| 1 | 1-108 | The hot sill, nearly silent: the mouse noses its dry dish and looks up |
| 2 | 109-132 | Cut on the first thunder: the storm in the jar |
| 3-4 | 133-192 | The mouse turns towards the sound; the jar over its shoulder |
| 5-7 | 193-300 | It runs to the jar, stands up against the glass and pushes, twice |
| 8-9 | 301-360 | It gives up and sits with its back to the jar. The empty dish |
| 10-11 | 361-408 | All sound stops. The storm leans towards it, and a crack climbs the glass |
| 12 | 409-432 | The jar breaks (frame 414) |
| 13-14 | 433-600 | The storm comes out through the hole and rains into the dish; the mouse drinks |

## Build it

```bash
python3 examples/weather-in-a-jar/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film. `--size film` draws all 600 frames at 1920x1080 and 80 samples; on a CPU give each item time with
`--wall 3500`. The driver fetches 40 MB of models and 57 MB of recordings into `out/cache` the first time and refuses
any byte that is not the pinned one. `--plan-only` checks the timeline, the edit and the pins without an engine. The
stages are those of every film here: `kit`, `frames`, `sound` and `finish` (see
[Smoke and Silk](../smoke-and-silk/README.md#build-it)).

## The version 1 edit

```diff
- "crack_deg": 200
+ "crack_deg": 80
```

Shots 1 to 10 end before the crack starts, so their 384 frames are version 0's, the same call and the same bytes.
Shots 11 to 14 are drawn again, the sound is made again, and the film is put together again. The driver builds one
frame of each untouched shot from version 1's numbers too and fails unless every object, mesh, light, lens and material
is exactly where version 0 had it.

Try it by hand: any angle whose line from the jar passes over the dish waters it. The film prints which way it went,
`NOTE crack 200 WET True`, in each render's log.

## What it does not do

The storm is not simulated: the cloud is a noise volume moved along a path and the rain is drops placed by formula, so
every machine draws the same storm to the byte. The glass does not shatter. One shard is cut out of the wall and falls.
