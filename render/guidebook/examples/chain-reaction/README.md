# The Chain Reaction

A 26.8 s film (16:9, 642 frames at 24 fps, 1920x1080, with sound). At night on a kitchen table a mouse wants the cheese
on a set trap. It finds a lime on a cutting board and rolls it down into a run of eighty-five dominoes, to spring the
trap from afar. The run goes round the table and stops at the last, heavy block: it rocks and stays up. Then a second
mouse's nose comes into the picture and pushes. The trap snaps, the cheese flies and splits, and in the morning the two
of them share it.

The film is made twice. Version 1 changes one number, `board_yaw_deg` in [`world/params.json`](world/params.json), from
0 to 12. The ramp points a little to one side, the lime misses the first row and hits the second one, and the run ends
at the alarm clock instead of at the trap.

What it teaches:

- **One simulation for picture and sound.** [`world/bake.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/chain-reaction/world/bake.py) runs the rigid bodies once, in Blender, and
  writes where every block is at 240 steps a second and every contact with its impulse (`bake.json`, `bake.npz`). Every
  shot is posed from it, and [`world/mix.py`](world/mix.py) plays one wooden knock for each contact, as hard as that
  contact was. Nothing is placed by hand.
- **A clock that runs at any speed.** `CLOCK` in [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/chain-reaction/world/film.py) gives each shot its start on the
  bake's clock and how many of its steps a frame takes: ten is real time, two is slow motion, none is a held moment.
  The cuts follow the physics: the shot of the corner starts on the frame block 28 falls.
- **A run that repeats to the byte.** The bake uses one thread, so the same numbers give the same bytes on any run of
  the same Blender. That is what lets the driver keep it.
- **A photoreal set with nothing in the repository.** The models, textures and instruments are public CC0 files
  named by address, size and sha256. The mice, the dominoes, the cheese and the trap's bar are code.

## What is in the folder

```
build.py            one call of examples/common/scanfilm.py, the driver these films share
expected.json       the sizes, the one edit, the shots it reaches and the stages that run again
world/
  timeline.json     18 shots as first and last frame, and the stills of the contact sheet
  params.json       the table: the ramp, the lime, the two rows, the weights, the trap, the clock
  bake.py  bake.sh  the rigid bodies, once (Blender, one thread)
  film.py           the kitchen, the light, the dominoes posed from the bake; reads lib.py, mouse.py and shots.py
  mouse.py          the mouse: a rat's model made small and round, fur as hair curves, legs that step, joints posed by code
  shots.py          what happens in each shot: the mice, the trap, the cheese, the camera
  mix.py            the score, and one knock for every contact
  assets.json       103 files from Poly Haven; samples.json  71 recordings from VSCO 2 CE
../common/film/     kit.py (every model in one .blend), lib.py (materials, keys, cameras), sampler.py, sound.sh, finish.sh
```

## The shots

| Shot | Frames | What it is for |
| --- | --- | --- |
| 1 | 1-96 | Locked and nearly silent: the mouse, the cheese, the trap between them |
| 2-3 | 97-150 | The trap from above; its face |
| 4-6 | 151-252 | It sees the dominoes, goes to the lime, and pushes: the first big sound |
| 7-10 | 253-354 | The run: the first row, its face, the whole table, the corner |
| 11-12 | 355-426 | The last block rocks and stays up. All sound stops. A second nose comes in |
| 13-14 | 427-474 | It pushes; the trap snaps; the cheese flies and splits, in slow motion |
| 15-16 | 475-516 | Its face; the fallen row, the two pieces |
| 17-18 | 517-642 | Morning: the table, and one long calm shot of the two of them eating |

## Build it

```bash
python3 examples/chain-reaction/build.py --tenants-file <data>/tenants.json --out out
```

`--size ci` (the default) draws six small frames of every shot, 640x360 at 4 samples, through the same stages as the
whole film: it takes an ordinary laptop a quarter of an hour to an hour. `--size film` draws all 642 frames at
1920x1080 and 80 samples. On the hosted service that is about half an hour on its graphics machines; on a CPU a frame
takes a minute and a half, so give each item time with `--wall 3500`.

The driver fetches 62 MB of models and 78 MB of recordings into `out/cache` the first time (`--cache <folder>` keeps
them between runs) and refuses any byte that is not the pinned one. `--plan-only` checks the timeline, the edit and the
pins without an engine.

| Stage | Call | What it makes |
| --- | --- | --- |
| `kit` | `blender.render` | `kit.blend`: every model and texture, packed |
| `bake` | `sandbox.run` | `bake.json` and `bake.npz`: 10.5 s of rigid bodies and their contacts |
| `frames` | `blender.render`, one item a piece | a lossless or near-lossless part for every piece of a shot |
| `sound` | `sandbox.run` | `mix.wav`, 48 kHz stereo |
| `finish` | `sandbox.run` | the film, its 1280x720 copy and a sheet of twelve stills; `media.verify` checks the film |

## The version 1 edit

```diff
- "board_yaw_deg": 0
+ "board_yaw_deg": 12
```

The kit is reused. The bake runs again and everything after it follows: the lime leaves the ramp to one side, the first
row never falls, the twelve blocks of the second row do, and the last one knocks the clock. The mice find the trap still
set. Every shot is drawn again, because the ramp stands in every shot: even the opening, which does not see it, takes a little
of its light.

Try it by hand: make `"pitch"` 0.05 and the blocks stand too far apart to reach each other; make `"end": {"mass"}` 1 and
the last block falls by itself, so nobody needs a friend.

Both versions end in a world (`params.json` is the only file that differs), exported as `chain-reaction.rwb.gz` and, with
`--second-url`, imported into a fresh engine.

## What it does not do

The mice are not simulated: they are posed by code. The big mouse's paws are set down and lifted again with the ground
it covers, so its run in the wide shot no longer slides on the table. The push that starts it all and the push that ends
it are moving bodies in the bake, so the blocks answer them; the mouse's paw is then posed to be where that push is.
