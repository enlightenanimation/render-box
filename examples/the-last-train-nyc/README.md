# The Last Train, New York

An 84 s film (16:9, 2,016 frames at 24 fps, 1920x1080, with sound), a longer companion to
[The Last Train](../the-last-train/README.md). It is 1:09 in the morning in TOLLIVER ST, an invented local station
under a New York street. Three rats and a night porter each want something before the last train goes:

- **Pip**, a young rat, lost his family on last night's last train. He wants to get on tonight's, but he does not know
  where the doors stop.
- **Mags**, a mother rat, has her nest behind a broken tile at the west end of the platform. She wants to get the crust
  she has found home to her litter.
- **Grey**, an old rat, has lived under the bench for years and has never boarded a train. He wants to be left alone
  with whatever he can scavenge, so he takes Mags's crust.
- **The night porter**, seen only from a rat's height (rubber boots, a broom, a wet-floor sign), wants to finish
  sweeping and ride the train home.

The three lines cross. The porter's broom knocks the crust out of Mags's mouth, Grey snatches it, and the chase ends
on the worn patch of the yellow edge strip, right beside Pip. Grey jerks his head and Pip moves onto the patch. A
light grows in the tunnel; the train comes in at 14 m/s, brakes at 1.15 m/s2 and stops at frame 1340 with its rear
door on the worn patch, and the doors open at 1352. The porter steps aboard and Pip freezes. The chime sounds and the doors start to close; at 1650 they bite on the broom
handle the porter holds out, spring back, and Pip leaps through before they close at 1741. The train leaves at 1790.
On the empty platform Grey pushes the crust to the broken tile, small squeaks answer from behind it, and he goes back
under his bench as the tube that flickered all night steadies at frame 1975.

There is no dialogue. Every name, number and notice is invented: TOLLIVER ST, car 5207, HARROW POINT, NIGHT SERVICE,
TRACK WORK, LOST PROPERTY, STAND BACK. There are no real line names, route symbols, agency names, logos or adverts, and
the door chime is two notes of our own.

What it shows:

- **A station built in code round a few scans.** [`world/film.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-last-train-nyc/world/film.py)
  builds the platform from x -14.2 (the stairs) to 42 (a dark tunnel mouth): white 3 x 6 glazed tile with dirty grout
  and grime that rises from the floor, a mosaic name band, riveted I-beam columns with the paint chipped to rust,
  fluorescent strip lights, the yellow strip of domes along the edge worn smooth where the rear door stops, the track
  bed, sleepers and the third rail under its cover board, and puddles that reflect. [`world/dress.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-last-train-nyc/world/dress.py)
  adds the end walls, the stairs, the broken tile of the nest, the station clock (it clicks from 1:09 to 1:10 at frame
  150), four invented notices, 320 bits of litter for the broom and the train's wind, a drip into a puddle and the
  tube that flickers. The boots, the broom, the wet-floor sign, the bin, the box, the bag, the bun and the light
  fittings are Poly Haven scans; the textures under the code are Poly Haven's too.
- **Three rats from one.** [`world/cast.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-last-train-nyc/world/cast.py)
  takes The Last Train's rat ([`mouse.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-last-train-nyc/world/mouse.py),
  the same file) and makes three: Pip small with big ears and a light coat, Mags large and heavy with a torn ear, Grey
  with a kinked tail, a grizzled muzzle and a darker coat. Each breathes, twitches its ears and sniffs at its own rate,
  and steps with its paws set down where the ground is.
- **A porter from the knees down.** [`world/porter.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-last-train-nyc/world/porter.py)
  puts the scanned rubber boots on two legs with work trousers tucked into them, the hem of a hi-vis vest, a gloved
  hand, the broom and the sign. He walks between keys for his hips, and his boots step by the distance walked, so a
  planted boot stays put.
- **A train with its own clock.** [`world/train.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-last-train-nyc/world/train.py)
  builds three fluted stainless cars with sliding doors and lit windows (`film.py` builds the rear car's inside,
  with its poles, benches and speckled floor, for the shots aboard), and runs them on one schedule: in from the east, the stop at 1340, the doors at 1352, 1650 and 1741, away at 1790. Four
  shots shift that clock, as a cut does: 13 and 14 run it 140 frames early, so the train is still in the tunnel behind
  Grey and Pip and comes out of it in shot 14; 15 runs it 60 early and 23 runs it 60 late. The mix uses the same
  shifts.
- **Every shot written down.** [`world/shots.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/examples/the-last-train-nyc/world/shots.py)
  says who is in each shot, where they go, what the porter does, and the camera: position, aim, lens, f-stop and focus.
- **One mix from the same frames.** [`world/mix.py`](world/mix.py) plays the station's hum, the tubes, the drip, the
  broom, the train's approach, brakes and doors, the chime, the rats and a small score on sampled strings, harp,
  glockenspiel and triangle, all timed to the frames above; inside the car it is muffled.
- **A lens and a film stock.** [`finish/post_video.py`](finish/post_video.py) gives every frame a little bloom round
  the tubes, lateral colour at the edges, a vignette and fine grain strongest in the mid-tones, fresh on each frame.

## What is in the folder

```
world/
  timeline.json     24 shots as first and last frame, and one frame of each for the frame sheet
  kit.json          which Poly Haven models and textures, at which size; assets.json pins each file
  assets.json       89 files from Poly Haven (55 MB); samples.json  28 recordings from VSCO 2 CE (52 MB)
  mix.py            the sound, on ../common/film/sampler.py, from the film's frame numbers
finish/
  finish.sh, post_video.py   a shot's parts -> the lens pass -> one near-lossless shot file, an mp4 and a still
  cut.sh                     24 shot files and the mix -> the film and its frame sheet
  finish_all.sh              every shot's lens pass, then cut.sh, in one call
```

The scene scripts run inside Blender, so they are GPL-3.0-or-later and live in
[render-box-blender](https://github.com/enlightenanimation/render-box-blender/tree/main/examples/the-last-train-nyc/world):
`film.py` and what it reads (`lib.py`, `dress.py`, `train.py`, `mouse.py`, `cast.py`, `shots.py`, `porter.py`), and
`go.py`, the script the frames call runs. `python3 render/blender_files.py examples` puts them in `world/`. This
film's `lib.py` is `../common/film/lib.py` with one fix: a second object on a shared mesh keeps its own material.

## The shots

| Shot | Frames | What it is |
| --- | --- | --- |
| 1 | 1-120 | Wide at platform level, creeping forward: TOLLIVER ST at 1:09, empty; one tube flickers; a drip into a puddle |
| 2 | 121-192 | The station clock over the name band, from below; the minute hand clicks to 1:10 |
| 3 | 193-288 | Rat height at the foot of the stairs: Pip comes out of the dark and looks both ways |
| 4 | 289-360 | Under the bench, low and close: Grey's face in the dark, watching |
| 5 | 361-456 | The broken tile at the foot of the wall, and Mags squeezing out of it |
| 6 | 457-552 | Past the bin's back: Mags comes round the box to the crust and takes it |
| 7 | 553-648 | Low past the bin: the boots come down the platform and the wet-floor sign comes down |
| 8 | 649-744 | Out on the platform, looking back at the bin: the broom comes through at us and the crust flies |
| 9 | 745-816 | Low by the crust, looking up the platform: Grey comes out of the dark and snatches it |
| 10 | 817-936 | Tracking alongside, low: Grey with the crust, Mags at his tail |
| 11 | 937-1008 | Behind Pip on the strip, looking up the line into the tunnel, where a light is growing |
| 12 | 1009-1080 | Along the edge from the east: Pip near, Grey on the worn patch with the crust, Mags coming |
| 13 | 1081-1152 | On Grey from the wall side; Pip comes in across in front of him onto the worn patch |
| 14 | 1153-1248 | Low beside the rails by a column between the tracks: headlights out of the tunnel |
| 15 | 1249-1344 | Rat height on the edge: the stainless cars slide past, slowing, the tile reflected in the steel |
| 16 | 1345-1416 | From inside the car, low: the doors open on the three rats and warm light falls across them |
| 17 | 1417-1488 | Beside Pip on the patch: the boots hurry past and step aboard |
| 18 | 1489-1560 | Inside, low, at the open door: Pip on the threshold, the platform and TOLLIVER ST behind |
| 19 | 1561-1632 | On the platform behind Pip: the chime, and the doors start to close in front of him |
| 20 | 1633-1704 | Rat height at the door: the broom handle comes through, the doors bite on it and spring back |
| 21 | 1705-1776 | Inside, low: Pip leaps through at us, and the doors close behind him |
| 22 | 1777-1872 | Inside by the porter's boots: Pip on the speckled floor; the station slides away in the door windows |
| 23 | 1873-1920 | Low on the platform looking west: Grey with the crust, Mags beyond, the tail lights going |
| 24 | 1921-2016 | By the nest, a slow pull back: the crust goes in, Mags follows it, Grey goes home; the tube steadies |

## How it was made

This film has no `build.py` yet: it is not on [`common/scanfilm.py`](../common/scanfilm.py), the driver the other
photoreal films share, and it has no one-number edit and no second version. These are the Render Box calls that made
it, in order. Every call's inputs are files in storage or pinned addresses, so each one can be run again as it is.

1. **kit** (`blender.render`, script `kit.py` from `../common/film/`, 64x64, one sample): the 89 files of
   `world/assets.json`, each fetched by its address and SHA-256 under its `name`, packed into one `kit.blend`.
2. **frames** (`blender.render`, `blend: kit.blend`, `script: go.py`): inputs `kit.blend`, `go.py` and `film.tgz`,
   the scene scripts packed together (`tar -czf film.tgz film.py lib.py mouse.py dress.py shots.py train.py cast.py
   porter.py`). One call a few shots, one item every 12 frames (`frame_start`, `frame_end`), 1920x1080, 192 samples
   with denoising; shot 1 was drawn at 512 samples in items of 24 frames. Every item writes `part_<first>_<last>.mkv`.
   On a 16 vCPU machine a frame takes 35 to 50 seconds at 192 samples, and about 90 at shot 1's 512.
3. **finish** (`sandbox.run`, `entry: finish.sh`, argv `<shot name> <still frame> <part>...`): inputs `finish.sh`,
   `post_video.py` and the shot's parts, in order. It writes the shot's near-lossless `.mkv`, an mp4 and one still.
   Used to look at one shot; the film itself takes steps 3 and 5 in one call (below).
4. **sound** (`sandbox.run`, `entry: sound.sh` from `../common/film/`): inputs `sound.sh`, `sampler.py`,
   `world/mix.py`, `world/samples.json` and the 28 recordings as `rec/<name>.wav`, each by its pinned address. It
   writes `out/mix.wav`, 84 s at 48 kHz, levelled to about -21 dB.
5. **finish and cut** (`sandbox.run`, `entry: finish_all.sh`, argv the 24 frame-sheet frames as one comma list, each
   counted from its shot's first frame): inputs `finish_all.sh`, `post_video.py`, `cut.sh`, `mix.wav` and every part,
   named `parts/s01/part_0001_0024.mkv` and so on. Each shot goes through the lens pass into `shots/sNN.mkv`, then
   `cut.sh` joins the 24 with the mix into `out/last-train-nyc.mp4` and tiles `out/frame-sheet.jpg` (6 x 4 frames,
   from `world/timeline.json`'s stills).

`film.py` also reads an optional `look.json` beside it (exposure, haze, the tubes' strength and colour, motion blur);
without one it uses the look the film was made with.

## What it does not do

The rats and the porter do not decide anything: every move is a key in `shots.py`, and the steps follow the ground
each body covers. The porter is only ever seen from the knees down. The train's run is keyed, not simulated. The
crust is carried, dropped and pushed on keys, with no physics, and the litter lifts in the train's wind on a rule,
not a fluid. Nothing is wet that was not made wet: the puddles and the damp edges are set, and they do not change.
