---
name: render-box-title-sequence-and-credits
description: An opening title sequence or end credits for a film, series or game: a list of names set in a motion idea over picture, each credit readable for its time, timed to music, with a roll or cards that meet broadcast safe areas. Use it for "title sequence", "opening titles", "opening credits", "end credits", "credit roll". Not for: one logo or title card alone (a sting), a trailer, or a lower-third kit.
---

# Title sequence and credits

Use it when someone wants an opening title sequence or end credits for a film, series or game: a list of names set in a motion idea over picture, each credit readable for its time, timed to music, with a roll or cards that meet broadcast safe areas. Not for One logo or title card alone (a sting), a trailer, or a lower-third kit.

## What done looks like

- Opening titles 30 seconds to 3 minutes; end roll at a speed that keeps each name on screen 2 s or more; 1920x1080 or 3840x2160, 24 frames a second.
- Every credit inside title safe (10 percent), at least 36 px at 1080 lines, contrast at least 4.5 over the picture behind it.
- Order and wording exactly as the credits list says; no name misspelt or missing.
- Checks passed: `measure.layout` on every card; `measure.layout` on the finished render reads every name back from its frames, exactly as `credits.json` spells it; roll speed constant; music hits under the key cards.

## Define the look first

- **`credits.json`:** every card or roll block: role, names, order, contractual size.
- **`plates/`:** picture under the titles, if any.
- **From the person:** the credits list, the music, the length, the film's look.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code: goal · look (the style file's palette, line, texture and motion values) · fixed (what the person supplied) · checks (measured, then seen) · judge at (fixed frames or items) · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-title-sequence-and-credits`; the style file; the pages of the ops named here. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with title sequence and credits"}`; `docs_list {q: "what number passes for title sequence and credits"}`; `docs_list {q: "what should I do first on title sequence and credits"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/credits.json` · `src/index.html` · `src/timeline.js`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture {fps: 24, seconds: <length>}` on `src/index.html`: cards or a roll on one seekable timeline; plates are composited after with `ffmpeg.run`. To change a take, edit the source and save a new version, never new arguments.
**Judge.** Each card at its middle and the roll every 2 s: `measure.layout` with `min_font_px: 36`, `min_contrast: 4.5`, `safe_margin: 0.1`; then `measure.layout` on the finished video with `expect` set to every credit line of `credits.json` (one name or role line each): P01 fails any name not read back letter for letter from some frame, P04 warns when names appear out of the list's order; `measure.cuts` for cuts on the music. Compare with the parent. A fail names its cause and the direction of the next change.
**Ladder.** 1 plain cards on black from the list, check: every card passes `measure.layout` · 2 card timing on the music (lookup), check: key cards on bars · 3 the motion idea (lookup), check: text holds still while being read · 4 picture under the titles, check: contrast still at least 4.5 · 5 end roll, check: roll speed constant, each name 2 s on screen · 6 sound and the final mix, check: `sound.measure`. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: names must be exact. Not for a generator: generated plates may sit behind the type.

## Steps

1. **Lock the list** from `credits.json`; the order and spelling are the contract.
2. **Set the type** in the film's face; sizes by billing; every card inside title safe.
3. **Time** each card at least 2 s plus 0.25 s a name, on the music's bars (`music.beats`).
4. **Build the motion** in a page (`render-box-pages`): the idea moves between cards; text is still while read.
5. **Check** each card with `web.snapshot` and `measure.layout` over its plate.
6. **Capture** with `web.capture`, composite plates with `ffmpeg.run`, mix music with `mix.build`, verify with `media.verify`.
7. **Read the names back** from the finished render: `measure.layout` with `layout` the video and `expect` the credit
   lines in list order. For a roll, set `sample_fps` so each name is sampled at least twice while on screen (a name
   held 2 s needs 1; a fast roll needs 4). Each miss names the nearest reading and its time: open that frame, fix the
   card's text at its source, render, read again. Lines read that match no listed name come back in
   `credits.unlisted_lines`; a role title belongs there, a stray or doubled name does not.

## Add complexity in this order

1. White cards on black, cut on the music.
2. A typeface and layout system.
3. One motion idea between cards.
4. Picture under the titles.
5. An end roll.
6. A full designed sequence with 3D or drawn plates.

## Sub-kinds

- **Card titles:** one credit at a time over picture.
- **End roll:** constant speed, two columns of role and name.
- **Designed opener:** an idea (paper, ink, maps, objects) carries the names.
- **Game credits:** long roll, studio sections, often playable.
- **Series opener:** 30 to 60 s, the same every episode, names as a block.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | core | Through image.torn_edge (held on twos) | none |
| Flat vector (`flat-vector`) | core | Through svg.render | none |
| Motion graphics (`motion-graphics`) | core | Through web.capture | none |
| Kinetic typography (`kinetic-typography`) | core | Through web.capture (type timeline) | none |
| Abstract 3D motion design (`abstract-3d-motion-design`) | core | Through blender.render (soft forms) | none |
| Limited palette and noir (`limited-palette-and-noir`) | core | Through image.palette_lut | none |
| Analog film and archive (`analog-film-and-archive`) | core | Through image.film_look | none |
| Photoreal 3D (`photoreal-3d`) | works | Through blender.render (Cycles) | none |
| Stylized 3D (`stylized-3d`) | works | Through blender.render (EEVEE, on a GPU machine; soft toon light) | none |
| Toon and cel (`toon-and-cel`) | works | Through blender.lineart_svg or drawn flat frames | none |
| Anime (`anime`) | works | Through drawn cel frames > image.anime_fx (speed lines, impact frames) | none |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Through image.watercolour | none |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Through image.boil | none |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Through image.hatch | none |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Through puppet.render | none |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Through blender.render (glass, caustics) | none |
| Pixel art (`pixel-art`) | works | Through image.pixel_clean > image.palette_lock | none |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Through image.dither | none |
| Shader and generative (`shader-and-generative`) | works | Through glsl.render | none |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Through svg.strokes | none |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Through image.datamosh | none |
| Footage with VFX (`footage-with-vfx`) | works | Through filmed plate > image.cutout | none |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Through blender.render (hard surface, accent lights) | none |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Through image.film_look (tape) or web.capture | none |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Through blender.render (low poly, nearest filtering) | none |
| Isometric and miniature (`isometric-and-miniature`) | rare | Through blender.render (orthographic camera) | none |
| Hand-painted 3D (`hand-painted-3d`) | rare | Through blender.render (painted textures, no lights baked) | none |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Through splat.camera_path | none |

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Read | `measure.layout` per card | at least 36 px, contrast 4.5, 10 percent safe |
| On screen | card times | 2 s plus 0.25 s a name |
| Roll | frame offsets | constant speed |
| Names | `measure.layout` on the finished video, `expect` = `credits.json` lines | every line read back exactly (P01) |

## Not available yet

- No roll-speed op: compute the speed from the roll height and length in the timeline.
