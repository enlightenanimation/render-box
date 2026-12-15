---
name: infrared-false-colour-photo
title: Infrared false-colour photo
description: Colour infrared photography: living foliage turns magenta to red, skies go deep blue, skin goes pale and waxy, soil and sand go ochre; or the black and white variant where foliage glows white and skies go black.
aliases: infrared photography, colour infrared, color infrared, false colour photo, false color photo, aerochrome look, pink trees, red foliage, ir photo, infrared black and white, wood effect, 红外摄影, 假彩色, 粉色树叶, false colour, false color, pink foliage, red trees, surreal colours
not: A free choice of neon hues on purple is Retro 80s and 90s broadcast; a fixed two-ink ramp is Limited palette and noir.
---

# Infrared false-colour photo

Infrared film and converted cameras record light the eye does not see. Leaves reflect infrared strongly, so in the colour version they turn magenta, red or pink while the sky drops to deep blue; in the black and white version leaves glow white (the Wood effect) and skies turn nearly black. The look is a fixed channel swap, not a free palette: what is green in life is what changes.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Aerochrome colour.** Foliage magenta to red (mid-tones red minus green +15 or higher), sky deep blue #1C2E5A, skin pale, ground ochre; grain 2 to 4. Also called colour infrared film, magenta foliage. Route: footage or render > image.segment (foliage) > sandbox.run (channel map) > measure.grade.
- **Black and white infrared.** Saturation under 3; foliage luma above 0.85, sky luma under 0.15; soft halation of 4 to 8 px around bright leaves. Also called wood effect, white trees black sky. Route: footage or render > sandbox.run (foliage mask to white, sky to black, gblur halo) > measure.grade.
- **Golden infrared.** Foliage gold to orange (#E0A030), sky turquoise to blue, saturation mean 40 to 60. Also called gold foliage infrared, 590 nm look. Route: sandbox.run (channel map variant) > measure.grade.
- **False-colour satellite.** Near-infrared mapped to red, red to green, green to blue: vegetation red, water black, cities cyan-grey; a map-like top view. Also called vegetation in red, satellite false colour. Route: sandbox.run (band composite) > measure.grade.
- **Dreamy infrared portrait.** Skin luma 0.75 to 0.9 with little texture, veins faint, eyes dark; foliage pink behind; halation on highlights. Also called infrared portrait, porcelain skin. Route: footage > video.segment (person) > sandbox.run (channel map, halation) > measure.grade.

## What makes it read

1. What is green in life is not green here: mid-tones red minus green +15 or higher (`balance.mids` of `measure.grade`).
2. Skies are deep blue (#1C2E5A region) and darker than the ground.
3. Saturation is high and even: `saturation.mean` 35 to 80.
4. Grain of the film or sensor is present: `texture.grain` 1 to 5.
5. Luma mean 25 to 60: a daylight picture, not a night one.
6. Skin and white objects stay pale, near #F3E6E0.
7. The black and white variant reverses the sky: sky luma under 0.15, foliage over 0.85.

## Define the look first

- Palette: foliage #D6336C to #F48FB1, sky #1C2E5A, ground #E9C46A, skin and whites #F3E6E0.
- Channel map: foliage by mask (hue 70 to 160 degrees or `image.segment`), sky by mask or by position, everything else hue-rotated 180 degrees at low strength.
- Light: bright daylight, sun behind or to the side; infrared needs sun.
- Lens: wide, 24 to 35 mm, deep focus.
- Type: plain sans in white or the sky blue.
- Motion: slow pans across trees, wind in leaves; 24 or 25 fps.
- Texture: grain 3 %, a 4 px halation on the brightest leaves.
- Write these values in `src/look.json` in the world; the worked take reads exactly that file.

## Build it

### On footage or a photograph

1. Mask the vegetation: `image.segment` or `video.segment` with a prompt for trees and grass, or a hue key (H 70 to 160, S over 0.2).
2. In `sandbox.run`: inside the mask, map luma to the foliage ramp (#8E1E46 to #F48FB1); outside, `colorchannelmixer` to swap red and blue at 60 to 80 % and lower green; sky by its own mask to #1C2E5A.
3. Halation: blur the brightest foliage by 4 px and add at 20 %; grain `noise=alls=6:allf=t` last.

### Cycles route

1. Give every foliage material an override colour by an attribute (`is_foliage`) and render an `object_id` pass to mask it.
2. World sky colour set to #1C2E5A, sun strength 4 to 5; the rest of the grade in `sandbox.run` as above.

### Grade and finish

- **View transform:** Standard (the colours are chosen, not measured).
- **Contrast:** Contrast 40 to 60; sky darker than ground.
- **Palette and saturation:** Mid-tones red minus green +15 or more; saturation mean 35 to 80.
- **Texture and order:** Channel map, then halation, then grain.
- **Measure:** `measure.grade` `balance.mids`, `saturation`, `texture.grain`.
- **Apply with:** `image.segment`, `video.segment`, `sandbox.run`, `video.grade`, `measure.grade`.

### Sound

- **Palette:** Airy pads, field recordings of wind and insects, a slowed acoustic guitar.
- **Tempo and rhythm:** 60 to 80 bpm or free.
- **Mix and effects:** Wide reverb, gentle high shelf; -16 LUFS for web.
- **Made with:** `music.midi` + `music.render`, `sound.cues` ambience, `mix.build`.

### Operations and skills used today

`image.segment`, `video.segment`, `sandbox.run`, `video.grade`, `blender.render`, `measure.grade`, `video.frames`, `media.verify`.

### Worked source

`examples/common/grid/infrared-false-colour-photo/` holds this style's `look.json` and a README; the drawing program both takes ran is `examples/common/grid/screen-and-photo-takes/take.py`, with its scripted readings in `readings.py` there.

### First render

The smallest source-only world that shows this look. It ran through `sandbox.run` on 14 Dec 2026 (see Two takes through the judge).

```json
{
  "goal": "A product still in the Infrared false-colour photo look, judged against this page's values.",
  "style": "Infrared false-colour photo",
  "checks": [
    "What is green in life is not green here: mid-tones red minus green +15 or higher (balance.mids of measure.grade)",
    "Skies are deep blue (#1C2E5A region) and darker than the ground",
    "Saturation is high and even: saturation.mean 35 to 80"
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

Slow: pans across a tree line, wind moving leaves, a walk through a meadow. 24 or 25 fps, no held frames, dissolves allowed.

## Production

This style follows the `live-action-film` production pipeline (lead skill `render-box-cinematic-short`). The stages below change in this style; the rest run as that pipeline says: `conform`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `prep` | Lens: wide, 24 to 35 mm, deep focus. | as the base stage | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `workflow` | Set white balance first. | `image.segment`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `shoot` | Choose a source with healthy green vegetation and bright light. | `blender.render`, `video.segment`, `image.segment`, `image.film_look` | `measure.grade`: `measure.grade` `balance.mids`, `saturation`, `texture.grain`. |
| `dailies` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `edit` | 24 or 25 fps, no held frames, dissolves allowed. | as the base stage | `measure.cuts`: hard cuts land on the planned cut times |
| `mix` | Tempo and rhythm: 60 to 80 bpm or free. | `music.midi`, `music.render`, `sound.cues`, `mix.build` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | Save the swap as a reusable preset (`ffmpeg.run` channel mixer). | `ffmpeg.run`, `measure.grade`, `measure.visual`, `media.verify` | `measure.grade`: vegetation mask pixels fall in the target hue range (`measure.grade`) |

## Loop

**Look brief.** Infrared false-colour photo adds these lines to `src/look.md`, each with a value: frame, palette, light, lens, type, motion, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes infrared false-colour photo look right"}`; `docs_list {q: "what goes wrong with infrared false-colour photo"}`; `docs_list {q: "how do I check infrared false-colour photo is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` on each, checked against What makes it read; motion by the share of repeated frames.
**Ladder.** 1 one still with the frame and palette only, check: the grade's palette and luma values · 2 the full light and type on that still, check: every value of What makes it read that a still shows · 3 motion at the look's own cadence, check: held-frame share · 4 texture and finish, check: grain and edges, and every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Mid-tones red minus green +15 or more (take: +44.1).
- Saturation mean 35 to 80 (take: 60.0); grain 1 to 5 (take: 3.0); luma mean 25 to 60 (take: 44.2).
- Common failures: (1) the whole frame is hue-rotated and skin turns green: map only the vegetation and the sky; (2) the sky stays light blue: it must go darker than the ground; (3) no foliage in the frame, so nothing shows the look: put trees or grass in every shot.
- `measure.grade` reads luma, clipping, saturation and balance; its palette and texture readings (`palette.colours`, `texture.edges`, `texture.grain`) come with the round 19 judge change. Held frames, fringe share and disparity are scripted in `sandbox.run`.

## Two takes through the judge

Run on 14 Dec 2026 through the real `sandbox.run` (Python with numpy and Pillow), 480x270, judged with `measure.grade`'s numbers. Take 1 is a Product ad packshot still; take 2 a Title and logo sting of 24 frames at 24 fps, judged on its middle frame and its frame differences. The nearest neighbour, Retro 80s and 90s broadcast, was drawn by the same program from its own page's defaults (ground #12002B, sunset bands, cyan grid).

| Take | Passes | Readings | Neighbour fails | Palette distance to the neighbour |
| --- | --- | --- | --- | --- |
| Product ad packshot | yes | mid_rg 44.05, sat_mean 59.98, grain 2.97, luma_mean 44.19 | sat_mean, grain, luma_mean | 14.84 |
| Title and logo sting | yes | mid_rg 44.22, sat_mean 60.03, grain 2.97, luma_mean 44.27 | sat_mean, grain, luma_mean | 15.71 |

Palette distance is the share-weighted RGB distance from this take's top colours to the neighbour's, in per cent of the colour cube's diagonal (0 is the same colours).

## Not available yet

- A foliage mask that runs without a prompt (vegetation index from an RGB frame).
- A sky mask operation (script today).

Not verified for this page:

- The colour of real Aerochrome varies by filter and exposure; the hex values are a chosen default, not measured from film scans.
- Sound is written from general practice; nothing here was mixed or measured.

## Sources

- https://en.wikipedia.org/wiki/Infrared_photography
- https://en.wikipedia.org/wiki/False_color
- https://ffmpeg.org/ffmpeg-filters.html#colorchannelmixer

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.json`, `src/brief.json`, `src/take.py`) once · search: "Infrared false-colour photo", "infrared photography", "world.render.json"
2. **Fix the look** (write palette, channel map, light, lens, type, motion, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Mid-tones red minus green +15 or more (take: +44.1) · search: "colour infrared", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Aerochrome colour", "Black and white infrared"
4. **Lay out the assembly** (a stub that renders nothing at `src/stages/mask.py`, `src/stages/swap.py`, `src/stages/glow.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build mask** on its own branch (`src/stages/mask.py`: the foliage and sky masks; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment` · world `world_branch`, `world_change` · check: Saturation mean 35 to 80 (take: 60.0); grain 1 to 5 (take: 3.0); luma mean 25 to 60 (take: 44.2) · search: "infrared false-colour photo mask"
6. **Build swap** on its own branch (`src/stages/swap.py`: the channel swap; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment` · world `world_branch`, `world_change` · check: Saturation mean 35 to 80 (take: 60.0); grain 1 to 5 (take: 3.0); luma mean 25 to 60 (take: 44.2) · search: "infrared false-colour photo swap"
7. **Build glow** on its own branch (`src/stages/glow.py`: the glow and grain; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment` · world `world_branch`, `world_change` · check: Saturation mean 35 to 80 (take: 60.0); grain 1 to 5 (take: 3.0); luma mean 25 to 60 (take: 44.2) · search: "infrared false-colour photo glow"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `video.grade`, `measure.grade`, `media.verify` · world `world_change` · check: every item under Checks, legible text included · search: "Infrared false-colour photo grade", "Infrared false-colour photo sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`mask` builds `src/stages/mask.py`; `swap` builds `src/stages/swap.py`; `glow` builds `src/stages/glow.py` · merge order: mask, then swap, then glow; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: channel weights are trunk's `src/look.json`; a clash in `src/take.py` is `take_both` in stage order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Aerochrome colour sub-look's values into `src/look.json`, take-b the Black and white infrared values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
