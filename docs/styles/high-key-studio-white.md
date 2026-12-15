---
name: high-key-studio-white
title: High-key studio white
description: Commercial studio photography on white: a seamless white sweep that clips to pure white, soft wrap-around light, a soft contact shadow under the subject, low saturation except the product itself, and no grain.
aliases: high key, high-key photography, white background product, white seamless, white sweep, e-commerce photo, catalogue photo, pure white backdrop, clean studio white, apple style product shot, packshot on white, 高调摄影, 白底商品图, 白色无缝背景, white background, pure white, on white, seamless white, bright white
not: Flat colour shapes on a paper-tone ground with no gradients are Flat vector; a modelled scene with a toned backdrop and real light falloff is the Studio product shot sub-look of Photoreal 3D.
---

# High-key studio white

Everything is bright. The backdrop is lit to pure white so it disappears, light comes large and soft from the front and above, and only the subject carries colour and shape, sitting on a soft grey contact shadow so it does not float.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **E-commerce packshot.** Background 255 white over 50 % or more of the frame, product centred filling 70 to 85 % of the height, contact shadow 15 to 30 % black. Also called product on white, marketplace photo. Route: blender.render (white world, shadow catcher) or image.remove_background > sandbox.run (white composite) > measure.grade.
- **High-key portrait.** Skin luma 0.7 to 0.85, background clipped, shadows lifted (black point 20 or more), clamshell light. Also called white portrait, bright beauty light. Route: footage or render > video.remove_background > sandbox.run (white ground) > measure.grade.
- **Floating product.** Product at a 10 to 20 degree tilt above a faint elliptical shadow 30 to 60 px below; slow spin. Also called levitating product, product in the air. Route: blender.render (shadow catcher, turntable) > measure.grade.
- **Minimal tech keynote.** White to light grey sweep (100 to 94 luma), silver and glass product with soft reflections, thin black sans type, ease in-out moves. Also called keynote product reveal, clean tech reveal. Route: blender.render > web.capture (type) > media.join > measure.grade.
- **Flat lay on white.** Top-down, objects arranged on a grid with equal gaps, soft shadows to the lower right at 10 to 15 %. Also called top down on white, knolling. Route: blender.render (orthographic top view) or sandbox.run (cut-outs on white) > measure.grade.

## What makes it read

1. White is pure: luma median 92 to 100 and 35 to 85 % of pixels clipped to white (`clipped.white`).
2. Colour is rationed: saturation mean 0 to 10 on the backdrop (a crop beside the subject); the subject keeps its own colour, and a coloured product filling 15 % of the frame lifts the whole-frame mean past 10 by itself.
3. Shapes are soft: `texture.edges` 0 to 2.5 %, no outlines.
4. No grain: `texture.grain` 0 to 0.5.
5. A contact shadow 15 to 30 % dark lies under the subject; nothing else is dark.
6. Light is large and soft: shading on the product changes smoothly, no hard shadow edge.

## Define the look first

- Palette: #FFFFFF ground fading to #F0F0F0 at the floor; product colours as they are; type #2B2B2B.
- Light: a large softbox from front above, two strip lights for edges; the background lit 1 to 2 stops brighter than the subject.
- Lens: 85 to 100 mm equivalent, f/8 to f/11: the whole product sharp.
- Shadow: one soft contact shadow, blur 9 to 12 px at 480 p, 25 to 30 % black.
- Type: thin or regular sans, dark grey, small.
- Motion: slow turntable or push; ease in-out; 30 fps.
- Texture: none.
- Write these values in `src/look.json` in the world; the worked take reads exactly that file.

## Build it

### Cycles route

1. World colour white at strength 1.5 to 2 so the background clips; a ground plane marked Shadow Catcher with film transparent, then composite over white.
2. Area lights 1 to 2 m square; AgX with look Base Contrast, exposure +0.5 to +1. Unrun on this Mac: farm case `blender.render` smoke case with this page's First render scene.

### From a photograph or footage

1. `image.remove_background` or `video.remove_background` for the subject; composite on white in `sandbox.run`; draw the contact shadow as a blurred ellipse at 28 %.
2. `video.grade` or curves to lift the subject's shadows so the black point stays above 10.

### Grade and finish

- **View transform:** AgX, exposure raised until the backdrop clips.
- **Contrast:** Background clipped; subject contrast moderate.
- **Palette and saturation:** Saturation mean under 10 on the backdrop; the product as it is.
- **Texture and order:** No grain; a 0.5 px soften on composites.
- **Measure:** `measure.grade` median, `clipped.white`, saturation mean, edges, grain.
- **Apply with:** `blender.render`, `image.remove_background`, `video.remove_background`, `sandbox.run`, `video.grade`, `measure.grade`.

### Sound

- **Palette:** Clean piano or marimba, soft clicks, a light whoosh on moves.
- **Tempo and rhythm:** 100 to 120 bpm.
- **Mix and effects:** Bright and clear, short reverb; -14 LUFS for social.
- **Made with:** `music.midi` + `music.render`, `sound.design`, `mix.build`.

### Operations and skills used today

`blender.render`, `blender.preview`, `image.remove_background`, `video.remove_background`, `image.cutout`, `sandbox.run`, `video.grade`, `measure.grade`, `media.verify`.

### Worked source

`examples/common/grid/high-key-studio-white/` holds this style's `look.json` and a README; the drawing program both takes ran is `examples/common/grid/screen-and-photo-takes/take.py`, with its scripted readings in `readings.py` there.

### First render

The smallest source-only world that shows this look. It ran through `sandbox.run` on 14 Dec 2026 (see Two takes through the judge).

```json
{
  "goal": "A product still in the High-key studio white look, judged against this page's values.",
  "style": "High-key studio white",
  "checks": [
    "White is pure: luma median 92 to 100 and 35 to 85 % of pixels clipped to white (clipped.white)",
    "Colour is rationed: saturation mean 0 to 10 on the backdrop (a crop beside the subject); the subject keeps its own colour, and a coloured product filling 15 % of the frame lifts the whole-frame mean past 10 by itself",
    "Shapes are soft: texture.edges 0 to 2.5 %, no outlines"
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

Calm: a turntable of 8 to 12 seconds a turn, a slow push, parts sliding apart in an exploded view. 30 fps, eased, continuous.

## Production

This style follows the `commercial` production pipeline (lead skill `render-box-product-ad`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `edit`, `versions`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `ppm` | Keep the background a true 255 without crushing it up with levels. | `sandbox.run`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `production` | Light the background separately so it reads white, without washing over the subject. | `blender.render`, `sandbox.run` | `measure.grade`: `measure.grade` median, `clipped.white`, saturation mean, edges, grain. |
| `sound` | Tempo and rhythm: 100 to 120 bpm. | `music.midi`, `music.render`, `sound.design`, `mix.build` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | Check the white with `measure.grade`, and set the `blender.render` view transform for it. | `measure.grade`, `blender.render`, `image.remove_background`, `video.remove_background` | `measure.grade`: background pixels at 255 in a sampled border region (`measure.grade`) |

## Loop

**Look brief.** High-key studio white adds these lines to `src/look.md`, each with a value: frame, palette, light, lens, type, motion, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes high-key studio white look right"}`; `docs_list {q: "what goes wrong with high-key studio white"}`; `docs_list {q: "how do I check high-key studio white is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` on each, checked against What makes it read; motion by the share of repeated frames.
**Ladder.** 1 one still with the frame and palette only, check: the grade's palette and luma values · 2 the full light and type on that still, check: every value of What makes it read that a still shows · 3 motion at the look's own cadence, check: held-frame share · 4 texture and finish, check: grain and edges, and every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Median 92 to 100 (take: 99.6); `clipped.white` 35 to 85 % (52.4); saturation mean 0 to 10 on the backdrop (0.9 over the whole frame of a neutral product); edges 0 to 2.5 (2.2); grain 0 to 0.5 (0).
- The flat-vector neighbour fails `clipped.white` (0: its ground is paper, not clipped) and saturation.
- Common failures: (1) the backdrop reads light grey: raise world strength or exposure until it clips; (2) the product floats: add the contact shadow; (3) the product is washed out by the exposure: light the backdrop separately from the subject; (4) over 85 % clipped to white: frame the subject larger or set it on a coloured plane; never lay a field over the subject or its motion.
- `measure.grade` reads luma, clipping, saturation and balance; its palette and texture readings (`palette.colours`, `texture.edges`, `texture.grain`) come with the round 19 judge change. Held frames, fringe share and disparity are scripted in `sandbox.run`.

## Two takes through the judge

Run on 14 Dec 2026 through the real `sandbox.run` (Python with numpy and Pillow), 480x270, judged with `measure.grade`'s numbers. Take 1 is a Product ad packshot still; take 2 a Title and logo sting of 24 frames at 24 fps, judged on its middle frame and its frame differences. The nearest neighbour, Flat vector, was drawn by the same program from its own page's defaults (ground #F4F1EA, flat fills, 12 % long shadow).

| Take | Passes | Readings | Neighbour fails | Palette distance to the neighbour |
| --- | --- | --- | --- | --- |
| Product ad packshot | yes | luma_median 99.61, clip_white 52.38, sat_mean 0.87, edges 2.21, grain 0.0 | clip_white, sat_mean | 4.96 |
| Title and logo sting | yes | luma_median 99.61, clip_white 52.39, sat_mean 0.87, edges 2.01, grain 0.0 | clip_white, sat_mean | 4.95 |

Palette distance is the share-weighted RGB distance from this take's top colours to the neighbour's, in per cent of the colour cube's diagonal (0 is the same colours).

## Not available yet

- A shadow-catcher preset for `blender.render` (scene setting today).

Not verified for this page:

- The Blender route has not been rendered; the take is a 2D composite.
- Sound is written from general practice; nothing here was mixed or measured.

## Sources

- https://en.wikipedia.org/wiki/High-key_lighting
- https://en.wikipedia.org/wiki/Product_photography
- https://en.wikipedia.org/wiki/Knolling
- https://docs.blender.org/manual/en/latest/render/cycles/object_settings/object_data.html

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.json`, `src/brief.json`, `src/take.py`) once · search: "High-key studio white", "high key", "world.render.json"
2. **Fix the look** (write palette, light, lens, shadow, type, motion, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run`, `image.remove_background` · world `world_change` · check: Median 92 to 100 (take: 99.6); `clipped.white` 35 to 85 % (52.4); saturation mean 0 to 10 on the backdrop (0.9 over the whole frame of a neutral product); edges 0 to 2.5 (2.2); grain 0 to 0.5 (0) · search: "high-key photography", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "E-commerce packshot", "Floating product"
4. **Lay out the assembly** (a stub that renders nothing at `src/stages/cutout.py`, `src/stages/white.py`, `src/stages/grade.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build cutout** on its own branch (`src/stages/cutout.py`: the product cut-out; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.cutout` · world `world_branch`, `world_change` · check: The flat-vector neighbour fails `clipped.white` (0: its ground is paper, not clipped) and saturation · search: "high-key studio white cutout"
6. **Build white** on its own branch (`src/stages/white.py`: the white ground and contact shadow; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.cutout` · world `world_branch`, `world_change` · check: The flat-vector neighbour fails `clipped.white` (0: its ground is paper, not clipped) and saturation · search: "high-key studio white white"
7. **Build grade** on its own branch (`src/stages/grade.py`: exposure and colour; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.cutout` · world `world_branch`, `world_change` · check: The flat-vector neighbour fails `clipped.white` (0: its ground is paper, not clipped) and saturation · search: "high-key studio white grade"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `video.grade`, `measure.grade`, `media.verify` · world `world_change` · check: every item under Checks, legible text included · search: "High-key studio white grade", "High-key studio white sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`cutout` builds `src/stages/cutout.py`; `white` builds `src/stages/white.py`; `grade` builds `src/stages/grade.py` · merge order: cut-out, then white, then grade; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: the white point is trunk's `src/look.json`; a clash in `src/take.py` is `take_both` in stage order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the E-commerce packshot sub-look's values into `src/look.json`, take-b the Floating product values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
In a page: the image's `vendor/pathtracer/` (three-gpu-pathtracer, MIT) path-traces a three.js product on white with soft contact shadows; the settings and the noise check are in `render-box-threejs` ("Path-traced light in a page"). Source: https://github.com/gkjohnson/three-gpu-pathtracer
