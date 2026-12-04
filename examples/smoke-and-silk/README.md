# Smoke and Silk

A 26.7 s film (16:9, 640 frames at 24 fps, 1920x1080, with sound). A white moth on a dark window sill sees a candle
and wants the light. It bats at the flame, is thrown back, climbs, and leaps. Time slows forty times as it reaches for
the flame. A silk curtain, lifted by the wind at the window, gets there first: the flame goes out, the silk takes the
moth out of the air, and at dawn it walks off the sill into the light it could not have had.

The film is made twice. Version 1 changes one number, `ramp.peak` in [`world/params.json`](world/params.json), from 40
to 12. Time slows only twelve times, so the moth reaches the flame before the silk does.

What it teaches:

- **One clock for picture and sound.** `speed(n)` in [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/smoke-and-silk/world/film.py) says how many times slower than
  life the moth's clock runs at film frame `n`, and `tau(f)` adds it up. Every wingbeat, every falling scale and every
  ember of dust is posed at `tau(f)`. [`world/mix.py`](world/mix.py) makes the wings' sound on the same clock and reads
  it through the same curve, so the wings slow and fall in pitch exactly as they do on screen.
- **Two clocks in one shot.** The wind has its own clock and does not slow (`blow(f)`). That is why the silk can win:
  from frame 388 it closes 13 cm while the moth, forty times slower, beats its wings twice.
- **A consequence that is measured, not told.** `singe()` in [`world/shots.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/smoke-and-silk/world/shots.py) finds how near the
  wing comes to the flame and how long it stays, and chars the wing by that much. In version 0 the nearest is 13 mm and
  the char is 0.0. In version 1 it is 0.99, and the last shot shows it.
- **A photoreal set with nothing in the repository.** The models, textures, skies and instruments are public CC0 files
  named by address, size and sha256. The moth, the silk, the flame, the wax and the smoke are code.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     14 shots as first and last frame, and the stills of the contact sheet
  params.json       the ramp: peak, centre, hold, ease
  film.py           the clock, the sill, the window, the candle; reads lib.py, moth.py and shots.py
  moth.py           the moth: fur as hair curves, wings, antennae, legs, each on its own joint
  shots.py          what happens in each shot: the moth, the silk, the smoke, the dust, the camera, the light
  mix.py            the score, the wings, the wind, the glass tones; every event placed by film frame
  assets.json       33 files from Poly Haven; samples.json  45 recordings from VSCO 2 CE
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | What it is for |
| --- | --- | --- |
| 1 | 1-112 | Dusk, locked and nearly silent: the moth in the foreground, the flame beyond it |
| 2 | 113-144 | The first hit: it flies at the flame and is thrown back |
| 3-4 | 145-200 | Its face; the flame, seen from where it stands |
| 5-7 | 201-296 | It tries again, and the flame gutters; smoke |
| 8 | 297-320 | It crouches |
| 9 | 321-392 | The leap. The clock goes from life's speed to forty times slower |
| 10 | 393-424 | The silk enters the frame, small, at the edge |
| 11 | 425-456 | The flame goes out (frame 432). All sound stops |
| 12-13 | 457-528 | Night: the silk has the moth |
| 14 | 529-640 | Dawn, one long calm shot |

The first two thirds are cut on a waltz at 90 beats a minute (16 frames a beat). The music enters after the first hit
and stops dead when the flame does.

## Build it

```bash
python3 examples/smoke-and-silk/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film: it takes an ordinary laptop a quarter of an hour to an hour. `--size film` draws all 640 frames at
1920x1080 and 80 samples. On the hosted service that is about half an hour on its graphics machines; on a CPU a frame
takes a minute and a half, so give each item time with `--wall 3500`.

The driver fetches 32 MB of models and 73 MB of recordings into `out/cache` the first time (`--cache <folder>` keeps
them between runs) and refuses any byte that is not the pinned one. `--plan-only` checks the timeline, the edit and the
pins without an engine.

| Stage | Call | What it makes |
| --- | --- | --- |
| `kit` | `blender.render` | `kit.blend`: every model and texture, packed |
| `frames` | `blender.render`, one item a piece | a lossless or near-lossless part for every piece of a shot |
| `sound` | `sandbox.run` | `mix.wav`, 48 kHz stereo |
| `finish` | `sandbox.run` | the film, its 1280x720 copy and a sheet of twelve stills; `media.verify` checks the film |

A frame's scene is built from nothing by `film.py` in two or three seconds and draws any shot alone, so any piece can
be drawn on any machine, in any order.

## The version 1 edit

```diff
- "ramp": {"peak": 40, "centre": 66, "hold": 72, "ease": 28}
+ "ramp": {"peak": 12, "centre": 66, "hold": 72, "ease": 28}
```

Shots 1 to 8 end before the clock slows, so their 320 frames are version 0's, the same call and the same bytes. Shots 9
to 14 are drawn again, the sound is made again, and the film is put together again. The driver does not take that on
trust: it builds one frame of each of the eight untouched shots from version 1's numbers too, and fails unless every
object, mesh, hair, light, lens and material is exactly where version 0 had it.

Try it by hand: change `"ease"` to 60 and the slow-down arrives like a brake instead of a blink; change `"centre"` to
90 and the moth is through the flame before time slows at all.

Both versions end in a world (`params.json` is the only file that differs), exported as `smoke-and-silk.rwb.gz` and, with
`--second-url`, imported into a fresh engine.

## What it does not do

The silk is animated, not simulated: travelling waves on a sheet whose leading edge is `hem(f)`. A cloth solver was not
needed for a sheet seen for five seconds, and a function repeats to the byte on every machine. The moth does not burn:
the char is a colour on the wing, by distance and time near the flame.
