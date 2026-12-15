---
name: anamorphic-widescreen-cinema
title: Anamorphic widescreen cinema
description: A 2.39:1 frame cut from a wider picture, with teal shadows and warm highlights, a horizontal blue flare streak, oval out-of-focus lights and fine grain: the feature-film look.
aliases: anamorphic, anamorphic lens, cinemascope, scope ratio, 2.39 to 1, widescreen cinema, letterboxed film look, teal and orange grade, blue streak flare, oval bokeh, blockbuster look, movie trailer look, 变形宽银幕, 电影宽画幅, 青橙色调, widescreen, cinematic bars, oval flares, hollywood, blockbuster, lens streaks, streaky flares
not: Grain, gate weave, stock colour and archive damage as the look belong to Analog film and archive; a modelled scene lit for realism without the lens signature is Photoreal 3D.
---

# Anamorphic widescreen cinema

The picture of a feature film shot through anamorphic glass: a frame 2.39 times as wide as it is high, a split grade that pushes shadows toward teal and highlights toward warm skin, a thin horizontal flare where a bright light crosses the lens, out-of-focus lights stretched into upright ovals, and grain kept fine.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Modern blockbuster.** Strong teal-orange split (shadows red minus green under -6, highlights red minus green over +15), contrast 55 to 70, flares on every practical light, grain 1 to 2. Also called action movie grade, summer tentpole look. Route: blender.render or footage > sandbox.run (split tone, flare) > measure.grade.
- **Seventies scope drama.** Softer contrast 40 to 50, warm overall (highlights red minus green +8 to +12, shadows near neutral), lifted black point 3 to 5, grain 3 to 4, flare amber not blue. Also called 70s film look, vintage scope. Route: footage or render > sandbox.run (curves, warm balance, noise) > measure.grade.
- **Night neon scope.** Low key (luma mean 10 to 20), blue flares from every lamp at 2 to 4 px height, oval bokeh of street lights across 20 to 40 % of the frame. Also called anamorphic night, streak flares at night. Route: blender.render (emission lamps, depth of field with aperture ratio 2) > sandbox.run (flare streaks) > measure.grade.
- **Desert epic.** Wide horizon in the lower third, highlights warm sand (red minus green +20 or more), sky toward teal, haze lifting the far plane by 10 to 20 luma, very slow push. Also called epic landscape scope, sand and sky widescreen. Route: blender.render (sun, volume haze) > sandbox.run (split tone, 2.39 crop) > measure.grade.
- **Trailer title card.** Black frame with letterbox, one line of wide-tracked serif or condensed type centred, a single flare passing over it in 12 to 20 frames, then a hard cut. Also called movie trailer title, scope title card. Route: svg.render or web.capture > sandbox.run (flare pass, crop) > media.transcode.

## What makes it read

1. The frame is 2.39:1. Delivered in 16:9 it carries black bars that hold 22 to 30 % of the pixels (`clipped.black` of `measure.grade`).
2. Shadows lean teal: in `balance.shadows`, red minus green is -4 or lower (teal is green and blue above red, so blue minus green alone does not show it). Read it on the picture cropped to 2.39:1 (the bars are neutral black and, counted as shadow, pull a -10 picture to -2).
3. Highlights lean warm: `balance.highlights` red minus green is +6 or higher.
4. A flare is a horizontal line 1 to 4 px high at 1080p, wider than half the frame, blue or amber, through the brightest light, never a ring of polygons.
5. Out-of-focus lights are upright ovals about twice as high as wide.
6. Grain is fine: `texture.grain` 1 to 4.
7. Motion is continuous: no held frames at 24 fps (held share 0 to 5 %).

## Define the look first

- Frame: 2.39:1 inside the delivery frame; for 1920x1080, bars of 138 px top and bottom (803 px picture height).
- Palette: shadows toward #0F3B44, mid-tones #2E5E6E, highlights toward #F2A65A; flare #4FA3FF; out-of-focus lights #F6C38A.
- Light: one motivated key, practical lights in frame to make flares and bokeh.
- Lens: 40 to 75 mm equivalent, shallow focus, oval bokeh (aperture ratio 2 in Blender's camera depth of field).
- Type: wide-tracked condensed sans or a classic serif, white or warm, centred.
- Motion: 24 fps; slow push or lateral dolly, under 3 % of frame width a second.
- Texture: grain 1.5 to 2.5 % monochrome, last in the chain.
- Write these values in `src/look.json` in the world; the worked take reads exactly that file.

## Build it

### Cycles route

1. Camera sensor fit horizontal, resolution 1920x803 (or render 1920x1080 and crop); depth of field on, `aperture_ratio` 2.0 for upright oval bokeh, F-stop 1.4 to 2.8.
2. Practical lights as small emissive spheres so they bloom and streak.
3. Compositor: Glare node, type Streaks, streaks 2, angle offset 0, fade 0.9, to make horizontal flares; tint by a Mix node toward #4FA3FF.
4. Split tone with Color Balance (lift toward teal, gain toward orange) in the compositor or later in `sandbox.run`.

### On footage or any render

1. In `sandbox.run` (bash): `crop=iw:iw/2.39`, then `pad=iw:ih*1.0:0:(oh-ih)/2` back to 16:9 with black; `colorbalance=rs=-0.08:gs=0.02:bs=0.06:rh=0.08:bh=-0.06` for the split; `noise=alls=4:allf=t` for grain.
2. Flare streak in numpy: a Gaussian 1.6 px high and 260 px wide at each light above luma 0.9, added in screen mode, tinted blue.
3. Oval bokeh on footage needs depth: `video.depth` gives the map; blur by depth with an upright elliptical kernel in `sandbox.run`.

### Grade and finish

- **View transform:** AgX, then the split tone.
- **Contrast:** Picture contrast 45 to 70 inside the bars; bars at 0.
- **Palette and saturation:** Shadows red minus green -4 or lower; highlights +6 or higher; skin kept within 10 degrees of its own hue.
- **Texture and order:** Split tone, flare, crop, then grain last.
- **Measure:** `measure.grade`: `clipped.black` 22 to 30 % in 16:9; `balance`; `texture.grain` 1 to 4.
- **Apply with:** `blender.render`, `sandbox.run`, `video.grade`, `image.film_look`, `measure.grade`, `measure.grain`.

### Sound

- **Palette:** Low brass and string swells, deep sub hits on cuts, a riser before the title.
- **Tempo and rhythm:** Free or 60 to 90 bpm; big hits on picture cuts.
- **Mix and effects:** Wide stereo, long reverb on hits, film profile -27 LUFS or -16 for web.
- **Made with:** `music.midi` + `music.render`, `sound.design`, `mix.build` profile film.

### Operations and skills used today

`blender.render`, `blender.preview`, `sandbox.run`, `video.grade`, `image.film_look`, `video.depth`, `video.reframe`, `measure.grade`, `measure.grain`, `video.frames`, `media.verify`.

### Worked source

`examples/common/grid/anamorphic-widescreen-cinema/` holds this style's `look.json` and a README; the drawing program both takes ran is `examples/common/grid/screen-and-photo-takes/take.py`, with its scripted readings in `readings.py` there.

### First render

The smallest source-only world that shows this look. It ran through `sandbox.run` on 14 Dec 2026 (see Two takes through the judge).

```json
{
  "goal": "A product still in the Anamorphic widescreen cinema look, judged against this page's values.",
  "style": "Anamorphic widescreen cinema",
  "checks": [
    "The frame is 2.39:1",
    "Shadows lean teal: in balance.shadows of the picture cropped to 2.39:1, red minus green is -4 or lower (teal is green and blue above red, so blue minus green alone does not show it)",
    "Highlights lean warm: balance.highlights red minus green is +6 or higher"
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

24 fps, continuous movement: slow push-ins, lateral dollies, a rack focus to move attention. Flares travel with their light. Cuts are hard; a title card holds 2 to 3 seconds on black.

## Production

This style follows the `live-action-film` production pipeline (lead skill `render-box-cinematic-short`). The stages below change in this style; the rest run as that pipeline says: `conform`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `prep` | Compose for 2.39 to 1 from the start, using the width. | `media.verify`, `measure.layout`, `measure.grade` | `media.verify`: `media.verify` reports the 2.39 to 1 raster or matching letterbox |
| `workflow` | Frame: 2.39:1 inside the delivery frame; for 1920x1080, bars of 138 px top and bottom (803 px picture height). | `sandbox.run`, `measure.layout` | `measure.layout`: `measure.layout` keeps titles in safe area |
| `shoot` | Build anamorphic flares as horizontal streaks across the frame. | `blender.render`, `ffmpeg.run` | `measure.grade`: `measure.grade`: `clipped.black` 22 to 30 % in 16:9; `balance`; `texture.grain` 1 to 4. |
| `dailies` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `edit` | Cuts are hard; a title card holds 2 to 3 seconds on black. | as the base stage | `measure.cuts`: hard cuts land on the planned cut times |
| `mix` | Tempo and rhythm: Free or 60 to 90 bpm; big hits on picture cuts. | `music.midi`, `music.render`, `sound.design`, `mix.build` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | Grade with soft roll-off, then add grain after the output transform and judge it there (`video.grade`, `image.film_look`). | `video.grade`, `image.film_look`, `measure.grade`, `blender.render` | `measure.grade`: `measure.grade` shows highlight clipping within limit |

## Loop

**Look brief.** Anamorphic widescreen cinema adds these lines to `src/look.md`, each with a value: frame, palette, light, lens, type, motion, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes anamorphic widescreen cinema look right"}`; `docs_list {q: "what goes wrong with anamorphic widescreen cinema"}`; `docs_list {q: "how do I check anamorphic widescreen cinema is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` on each, checked against What makes it read; motion by the share of repeated frames.
**Ladder.** 1 one still with the frame and palette only, check: the grade's palette and luma values · 2 the full light and type on that still, check: every value of What makes it read that a still shows · 3 motion at the look's own cadence, check: held-frame share · 4 texture and finish, check: grain and edges, and every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set the words inside the picture band after the letterbox, at least 3 % of the full frame tall, never scaled down with the band.
- Signature: run `measure.grade` with `style: "anamorphic-widescreen-cinema"` on each still; it checks 2.39 bars above and below the picture (`clipped.black` 0.3 to 0.7); fine monochrome grain, last in the chain (`texture.grain` 0.3 to 4). A take that fails it does not read as this style, however its colours look.
- Bars: `clipped.black` between 22 and 30 % in a 16:9 delivery (the take read 25.9).
- Split, read on the picture cropped to 2.39:1: shadows red minus green -4 or lower (take: -6.6); highlights +6 or higher (take: +21.0). With the bars in, a credits card graded to -10 read -2.5, because the bars count as neutral shadow.
- Grain 1 to 4 (take: 1.5); held frames 0 to 5 % (take: 0).
- Common failures: (1) the grade is applied over the bars and lifts them: crop and pad after the grade; (2) teal shadows are checked as blue minus green and seem to fail: read red minus green; (3) the flare is a ring of lens ghosts: anamorphic flare is a line.
- `measure.grade` reads luma, clipping, saturation and balance; its palette and texture readings (`palette.colours`, `texture.edges`, `texture.grain`) come with the round 19 judge change. Held frames, fringe share and disparity are scripted in `sandbox.run`.

## Two takes through the judge

Run on 14 Dec 2026 through the real `sandbox.run` (Python with numpy and Pillow), 480x270, judged with `measure.grade`'s numbers. Take 1 is a Product ad packshot still; take 2 a Title and logo sting of 24 frames at 24 fps, judged on its middle frame and its frame differences. The nearest neighbour, Analog film and archive, was drawn by the same program from its own page's defaults (warm lifted blacks, grain 5, no bars).

| Take | Passes | Readings | Neighbour fails | Palette distance to the neighbour |
| --- | --- | --- | --- | --- |
| Product ad packshot | yes | clip_black 25.93, hi_rg 20.96, sh_rg -6.65, grain 1.52 | clip_black, sh_rg, grain | 30.38 |
| Title and logo sting | yes | clip_black 25.93, hi_rg 20.72, sh_rg -6.64, grain 1.53, holds 0.0 | clip_black, sh_rg, grain | 30.37 |

Palette distance is the share-weighted RGB distance from this take's top colours to the neighbour's, in per cent of the colour cube's diagonal (0 is the same colours).

## Not available yet

- A flare operation that finds lights and draws streaks (today a script in `sandbox.run`).
- An elliptical bokeh blur on footage driven by `video.depth` (script today).
- A reading of bokeh shape.

Not verified for this page:

- The Blender route (aperture ratio, Glare Streaks) is written from the manual and has not been rendered: it needs the farm's Blender lane (farm case: `blender.render` smoke case with this page's First render scene).
- Sound is written from general practice; nothing here was mixed or measured.

## Sources

- https://en.wikipedia.org/wiki/Anamorphic_format
- https://en.wikipedia.org/wiki/Orange_and_teal
- https://docs.blender.org/manual/en/latest/render/cameras.html
- https://docs.blender.org/manual/en/latest/compositing/types/filter/glare.html
- https://ffmpeg.org/ffmpeg-filters.html#colorbalance
- Desert epic: https://en.wikipedia.org/wiki/Widescreen
- Trailer title card: https://en.wikipedia.org/wiki/Trailer_(promotion)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.json`, `src/brief.json`, `src/take.py`) once · search: "Anamorphic widescreen cinema", "anamorphic", "world.render.json"
2. **Fix the look** (write frame, palette, light, lens, type, motion, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run`, `video.reframe` · world `world_change` · check: Signature: run `measure.grade` with `style: "anamorphic-widescreen-cinema"` on each still; it checks 2.39 bars above and below the picture (`clipped.black` 0.3 to 0.7); fine monochrome grain, last in the chain (`texture.grain` 0.3 to 4) · search: "anamorphic lens", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Modern blockbuster", "Seventies scope drama"
4. **Lay out the assembly** (a stub that renders nothing at `src/stages/frame.py`, `src/stages/lens.py`, `src/stages/grade.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build frame** on its own branch (`src/stages/frame.py`: the 2.39:1 reframe and letterbox; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.film_look`, `video.depth` · world `world_branch`, `world_change` · check: Bars: `clipped.black` between 22 and 30 % in a 16:9 delivery (the take read 25.9) · search: "anamorphic widescreen cinema frame"
6. **Build lens** on its own branch (`src/stages/lens.py`: flares, oval bokeh and edge squeeze; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.film_look`, `video.depth` · world `world_branch`, `world_change` · check: Bars: `clipped.black` between 22 and 30 % in a 16:9 delivery (the take read 25.9) · search: "anamorphic widescreen cinema lens"
7. **Build grade** on its own branch (`src/stages/grade.py`: the colour and grain; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.film_look`, `video.depth` · world `world_branch`, `world_change` · check: Bars: `clipped.black` between 22 and 30 % in a 16:9 delivery (the take read 25.9) · search: "anamorphic widescreen cinema grade"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `video.grade`, `measure.grade`, `measure.grain` · world `world_change` · check: every item under Checks, legible text included · search: "Anamorphic widescreen cinema grade", "Anamorphic widescreen cinema sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`frame` builds `src/stages/frame.py`; `lens` builds `src/stages/lens.py`; `grade` builds `src/stages/grade.py` · merge order: frame first (it sets the picture size), then lens, then grade; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: `src/look.json` is trunk's: a stage that needs another aspect asks; a both-side clash in `src/take.py` is `take_both` in stage order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Modern blockbuster sub-look's values into `src/look.json`, take-b the Seventies scope drama values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
