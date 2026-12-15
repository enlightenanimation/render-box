---
name: security-camera-footage
title: Security camera footage
description: The picture of a fixed surveillance camera: a high wide angle with barrel distortion, grey night-mode picture, low resolution softened by compression blocks, a burned-in camera name and timestamp, and a jerky 12 frames a second.
aliases: security camera, cctv, cctv footage, surveillance footage, surveillance camera, security cam, doorbell camera, bodycam, dashcam, timestamp overlay, caught on camera, 监控画面, 监控录像, 闭路电视, surveillance, cctv look, timestamp, security footage, store camera, overhead camera, security cam look
not: Tape tracking, scanlines and RGB splits are Glitch, CRT and Y2K screen; film grain and archive damage are Analog film and archive.
---

# Security camera footage

A cheap fixed camera recorded to disk: what makes it is the camera, not a tape or film. The view is high and wide with bent lines at the edges, night mode drops colour to grey, the picture is small and blurred and then compressed into soft blocks, a white timestamp with a dark outline sits in a corner, and motion steps because the recorder keeps about 12 frames a second.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Night-mode CCTV.** Saturation under 5, infrared illuminator hot spot in the centre, edges falling off by 30 to 40 %. Also called infrared cctv, grey cctv. Route: footage or render > sandbox.run (mono, vignette, compression, overlay) > measure.grade.
- **Daytime colour CCTV.** Washed colour (saturation mean 10 to 25), blown sky, strong compression in moving areas. Also called colour cctv, washed colour cctv. Route: footage or render > sandbox.run (desaturate, compress) > measure.grade.
- **Doorbell camera.** Strong fisheye (barrel 0.3 to 0.4), portrait or square frame, close faces, a motion box drawn around people. Also called ring camera look, doorbell fisheye. Route: footage > sandbox.run (fisheye remap, overlay) > measure.grade.
- **Bodycam.** Chest height, wide and shaky (`video.stabilize` in reverse: add shake), timestamp and unit number top right, 30 fps. Also called body camera, police bodycam. Route: footage or render > sandbox.run (shake, fisheye, overlay) > measure.grade.
- **Multi-camera grid.** Four or nine feeds in a grid with 2 px black gutters, each labelled CAM 01 to 09, one feed going to no-signal blue. Also called cctv wall, camera grid. Route: several renders > sandbox.run (grid) > measure.grade.

## What makes it read

1. Little colour: saturation mean 0 to 12 (night mode under 5).
2. A middle-dark picture: luma mean 20 to 60.
3. Soft: `texture.edges` 0 to 4 %, the burned-in text being the sharpest thing.
4. Compression, not grain: `texture.grain` 0 to 1, because blocks smooth fine noise away.
5. Motion steps: in a 24 fps delivery of a 12 fps recording, 40 to 60 % of frames repeat.
6. Lines bend toward the edges (barrel 0.15 to 0.4) and the corners fall off in light.
7. A timestamp and camera name burned in, white with a dark outline, ticking once a second.

## Define the look first

- Palette: greys; chroma kept at 5 to 10 % of the source.
- Camera: mounted 2.5 to 3 m high, looking down 20 to 35 degrees, 2.8 mm wide lens (barrel 0.18).
- Resolution: render or reduce to a third of the delivery size, then scale back up.
- Compression: JPEG or H.264 at a low rate (quality 20 to 25).
- Type: the recorder's monospaced or plain sans, 12 to 14 px at 480 p, top left: `CAM 03  2026-12-14 02:14:07`.
- Rate: 12 fps inside 24 or 25 fps.
- Texture: sensor noise before compression, 3 %.
- Write these values in `src/look.json` in the world; the worked take reads exactly that file.

## Build it

### Any picture to the camera's

1. In `sandbox.run`: mix toward grey (keep 8 % colour), downscale by 3 and up again bilinear, barrel remap with k 0.18, corner fall-off 35 %, noise seeded per recorded frame, overlay, then JPEG quality 22 per frame (or `libx264 -crf 38`).
2. Hold: frame i at 24 fps shows recorded frame floor(i/2).

### From 3D

1. `blender.render` with a camera high in a corner, 14 mm, at a third of the size; the grade above in `sandbox.run`. Unrun on this Mac: farm case `blender.render` smoke case with a corner camera.

### Camera damage by severity (imagecorruptions)

For repeatable sensor damage, a `sandbox.run` bash entry runs
`/opt/tools/sci/bin/python` with imagecorruptions (Apache-2.0): `corrupt(frame, corruption_name=..., severity=1..5)`
for `gaussian_noise` (night gain), `jpeg_compression` and `pixelate` (a recorder's bitrate), `motion_blur` and
`contrast` (a dirty dome). Read frames with `video.frames`, set `np.random.seed` once per clip so a re-run gives the
same damage, apply one severity per camera, and join with `ffmpeg.run`. Each step up in severity raises the error
against the clean frame, except `jpeg_compression`, whose severities 1 to 3 look alike: use 4 or 5 for a starved
recorder. Choose 2 or 3 for a day camera and 4 for night.

### Grade and finish

- **View transform:** Standard.
- **Contrast:** Moderate, lifted blacks from the sensor.
- **Palette and saturation:** Saturation mean 0 to 12.
- **Texture and order:** Grey, downscale, barrel, noise, overlay, compression last.
- **Measure:** `measure.grade` saturation, luma mean, edges, grain; held share from frame differences.
- **Apply with:** `sandbox.run`, `video.reframe`, `media.transcode`, `measure.grade`.

### Sound

- **Palette:** Usually none; or room tone, a buzzing light, distant traffic.
- **Tempo and rhythm:** No music.
- **Mix and effects:** Mono, band-limited, hiss; -20 LUFS.
- **Made with:** `sound.cues` ambience, `audio.fx`, `mix.build`.

### Operations and skills used today

`sandbox.run`, `blender.render`, `video.reframe`, `video.stabilize`, `media.transcode`, `measure.grade`, `video.frames`, `media.verify`.

### Worked source

`examples/common/grid/security-camera-footage/` holds this style's `look.json` and a README; the drawing program both takes ran is `examples/common/grid/screen-and-photo-takes/take.py`, with its scripted readings in `readings.py` there.

### First render

The smallest source-only world that shows this look. It ran through `sandbox.run` on 14 Dec 2026 (see Two takes through the judge).

```json
{
  "goal": "A product still in the Security camera footage look, judged against this page's values.",
  "style": "Security camera footage",
  "checks": [
    "Little colour: saturation mean 0 to 12 (night mode under 5)",
    "A middle-dark picture: luma mean 20 to 60",
    "Soft: texture.edges 0 to 4 %, the burned-in text being the sharpest thing"
  ],
  "op": "sandbox.run",
  "params": {
    "runtime": "python",
    "entry": "src/take.py",
    "outputs": "declared",
    "paths": [
      "out/still.png"
    ]
  },
  "sources": [
    "src/look.json",
    "src/brief.json",
    "src/take.py"
  ]
}
```

- `src/look.json`: this page's values (copy of the worked source's).
- `src/brief.json`: `{"kind": "packshot", "words": "NOVA", "sub": "cold brew, 250 ml"}`; `kind: sting` writes 24 frames instead.
- `src/take.py`: the shared drawing program.

**Pull.** `sandbox.run` writes `out/still.png` (or `out/f00.png` to `out/f23.png`).
**Judge first.** `measure.grade` on the still (or the middle frame), then the scripted readings for what the grade does not read.

## Motion

The camera never moves (bodycam and dashcam excepted); people move through the frame in steps at 12 fps. Cuts switch cameras; the timestamp jumps.

## Production

This style follows the `vfx-shot` production pipeline (lead skill `render-box-vfx-shot-on-footage`). The stages below change in this style; the rest run as that pipeline says: `breakdown`, `capture`, `previs`, `prep`, `lighting`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `turnover` | Cuts switch cameras; the timestamp jumps. | as the base stage | `measure.cuts`: hard cuts land on the planned cut times |
| `matchmove` | Mount the camera high on a wall corner, angled down about 45 degrees. | as the base stage | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `assets-anim` | The camera never moves (bodycam and dashcam excepted); people move through the frame in steps at 12 fps. | `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `comp` | Add noise with FFmpeg's noise filters (`ffmpeg.run`). | `ffmpeg.run`, `sandbox.run` | `measure.grade`: `measure.grade` saturation, luma mean, edges, grain; held share from frame differences. |
| `delivery` | Compress hard and decode again so blocks appear where neighbouring blocks quantise differently (`media.transcode`). | `media.transcode`, `media.verify`, `measure.grade`, `sandbox.run` | `media.verify`: `media.verify` reports the low frame rate and size |

No stage of this pipeline takes: Tempo and rhythm: No music. (`theme-tempo` in the studio pipeline); Palette: Usually none; or room tone, a buzzing light, distant traffic. (`score-sfx` in the studio pipeline); Mix and effects: Mono, band-limited, hiss; -20 LUFS. (`mix` in the studio pipeline).

## Loop

**Look brief.** Security camera footage adds these lines to `src/look.md`, each with a value: frame, palette, light, lens, type, motion, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes security camera footage look right"}`; `docs_list {q: "what goes wrong with security camera footage"}`; `docs_list {q: "how do I check security camera footage is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` on each, checked against What makes it read; motion by the share of repeated frames.
**Ladder.** 1 one still with the frame and palette only, check: the grade's palette and luma values · 2 the full light and type on that still, check: every value of What makes it read that a still shows · 3 motion at the look's own cadence, check: held-frame share · 4 texture and finish, check: grain and edges, and every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: the caption is an overlay set after noise, blur and scan lines; scene words are lit 3:1 against the wall.
- Saturation mean 0 to 12 (take: 1.1); luma mean 20 to 60 (30.7); edges 0 to 4 (2.4); grain 0 to 1 (0.0); held frames 40 to 60 % (52 %).
- The glitch neighbour fails saturation, edges (scanlines) and held frames.
- Common failures: (1) grain added after compression reads as a filter: add noise before; (2) a smooth 24 fps picture: hold every second frame; (3) the overlay is compressed into mush: draw it before compression at a size that survives, or after for a crisp recorder overlay.
- `measure.grade` reads luma, clipping, saturation and balance; its palette and texture readings (`palette.colours`, `texture.edges`, `texture.grain`) come with the round 19 judge change. Held frames, fringe share and disparity are scripted in `sandbox.run`.

## Two takes through the judge

Run on 14 Dec 2026 through the real `sandbox.run` (Python with numpy and Pillow), 480x270, judged with `measure.grade`'s numbers. Take 1 is a Product ad packshot still; take 2 a Title and logo sting of 24 frames at 24 fps, judged on its middle frame and its frame differences. The nearest neighbour, Glitch, CRT and Y2K screen, was drawn by the same program from its own page's defaults (3 px RGB split, scanlines every second row, blacks lifted 6 %, green cast 3 %).

| Take | Passes | Readings | Neighbour fails | Palette distance to the neighbour |
| --- | --- | --- | --- | --- |
| Product ad packshot | yes | sat_mean 1.12, luma_mean 30.74, grain 0.0, edges 2.39 | sat_mean, edges | 4.53 |
| Title and logo sting | yes | sat_mean 1.1, luma_mean 30.71, grain 0.0, edges 2.4, holds 0.52 | sat_mean, edges, holds | 4.51 |

Palette distance is the share-weighted RGB distance from this take's top colours to the neighbour's, in per cent of the colour cube's diagonal (0 is the same colours).

## Not available yet

- A fisheye remap operation (script today).
- A held-frame reading in an operation (script today).

Not verified for this page:

- Barrel and frame rate are common values for cheap recorders, not read from one product.
- Sound is written from general practice; nothing here was mixed or measured.

## Sources

- https://en.wikipedia.org/wiki/Closed-circuit_television
- https://en.wikipedia.org/wiki/Body_worn_video
- https://en.wikipedia.org/wiki/Smart_doorbell
- https://ffmpeg.org/ffmpeg-filters.html#lenscorrection

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.json`, `src/brief.json`, `src/take.py`) once · search: "Security camera footage", "security camera", "world.render.json"
2. **Fix the look** (write palette, camera, resolution, compression, type, rate, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Saturation mean 0 to 12 (take: 1.1); luma mean 20 to 60 (30.7); edges 0 to 4 (2.4); grain 0 to 1 (0.0); held frames 40 to 60 % (52 %) · search: "cctv", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Night-mode CCTV", "Doorbell camera"
4. **Lay out the assembly** (a stub that renders nothing at `src/stages/lens.py`, `src/stages/sensor.py`, `src/stages/overlay.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build lens** on its own branch (`src/stages/lens.py`: the reframe and lens distortion; rendered alone with the trunk's op and params) · ops `sandbox.run`, `video.reframe` · world `world_branch`, `world_change` · check: The glitch neighbour fails saturation, edges (scanlines) and held frames · search: "security camera footage lens"
6. **Build sensor** on its own branch (`src/stages/sensor.py`: noise, colour and compression; rendered alone with the trunk's op and params) · ops `sandbox.run`, `video.reframe` · world `world_branch`, `world_change` · check: The glitch neighbour fails saturation, edges (scanlines) and held frames · search: "security camera footage sensor"
7. **Build overlay** on its own branch (`src/stages/overlay.py`: the time stamp and camera name; rendered alone with the trunk's op and params) · ops `sandbox.run`, `video.reframe` · world `world_branch`, `world_change` · check: The glitch neighbour fails saturation, edges (scanlines) and held frames · search: "security camera footage overlay"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `media.transcode`, `measure.grade`, `media.verify` · world `world_change` · check: every item under Checks, legible text included · search: "Security camera footage grade", "Security camera footage sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`lens` builds `src/stages/lens.py`; `sensor` builds `src/stages/sensor.py`; `overlay` builds `src/stages/overlay.py` · merge order: lens, then sensor, then overlay (the overlay is drawn last, clean); one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: frame rate and resolution are trunk's `src/look.json`; a clash in `src/take.py` is `take_both` in stage order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Night-mode CCTV sub-look's values into `src/look.json`, take-b the Doorbell camera values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- https://github.com/bethgelab/imagecorruptions (imagecorruptions, Apache-2.0: repeatable camera damage)

## The signal itself (ntsc-rs)

For real colour bleed, dot crawl, head-switching noise and tracking faults, run `ntsc-rs-cli` in a `sandbox.run` bash script over the finished clip (amd64 engines): `-c ffv1 -j '{"version":1,"random_seed":7,...}'`, then FFmpeg to H.264. Raise `chroma_delay_horizontal` and `chroma_lowpass_in` for more bleed, `head_switching` and `tracking_noise` for tape; keep `random_seed` fixed so a re-render matches. Measured 14 Dec on SMPTE bars (640x480, 1 s, Debian GStreamer 1.24): the mean chroma error against the source grew from 22.3 to 23.8, 25.3 and 28.2 as chroma_delay_horizontal went 0, 3, 6, 12, the same seed gave identical frames, and a second of 640x480 took 0.4 s and 169 MB. Source: https://github.com/valadaptive/ntsc-rs (the program GPL-3.0, its signal library MIT OR ISC OR Apache-2.0).
