---
name: render-box-sticker-and-emoji-pack
description: A set of 8 to 40 stickers or custom emoji around one character or theme: each a clean cut-out with a white rim, static or a short loop, sized and packed for a messaging or streaming platform. Use it for "sticker pack", "sticker set", "emoji pack", "custom emoji", "animated stickers". Not for: one illustration, a game sprite atlas, a logo animation, or a printed poster.
---

# Sticker and emoji pack

Use it when someone wants a set of 8 to 40 stickers or custom emoji around one character or theme: each a clean cut-out with a white rim, static or a short loop, sized and packed for a messaging or streaming platform. Not for One illustration, a game sprite atlas, a logo animation, or a printed poster.

## What done looks like

- 8 to 40 stickers sharing one character, line weight, palette and rim.
- Each sticker on a transparent ground: 512x512 for most messaging apps, 112, 56 and 28 px for streaming emotes; animated ones loop in 1 to 3 seconds at 12 to 30 frames a second.
- A white rim of 4 to 8 px at 512 px around every shape, and nothing touching the canvas edge.
- Checks passed: no drawing touches its cell border, every animated loop has no seam, every sticker still reads at its smallest size.

## Define the look first

- **`set.json`:** the list of stickers, each an emotion or phrase (hello, thanks, laugh, sorry, love, angry, sleepy, ok).
- **`character/`:** the character sheet: front view, expressions, palette.
- **From the person:** the character or theme, the platform (it fixes sizes and formats), the language of any words.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code: goal · look (the style file's palette, line, texture and motion values) · fixed (what the person supplied) · checks (measured, then seen) · judge at (fixed frames or items) · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-sticker-and-emoji-pack`; the style file; the pages of the ops named here. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with sticker and emoji pack"}`; `docs_list {q: "what number passes for sticker and emoji pack"}`; `docs_list {q: "what should I do first on sticker and emoji pack"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/set.json` · `src/draw.py` · `src/palette.json`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `sandbox.run {runtime: "python", entry: "src/draw.py"}`: every sticker of the set as frames in `out/<name>/`. To change a take, edit the source and save a new version, never new arguments.
**Judge.** Per sticker: `sprite.flipbook {loop: true, border: 2}` on its frames (bleed and seam); `image.palette_lock` against `src/palette.json`; `image.sheet` of the whole set at the smallest delivery size, then look. Compare with the parent at the same stickers. A fail names its cause and the direction of the next change.
**Ladder.** 1 one static sticker at 512 px with its rim, check: `sprite.flipbook` finds no bleed · 2 the whole static set on one palette, check: `image.palette_lock` finds no stray colour · 3 the set read at the smallest size (lookup), check: an `image.sheet` at 28 or 56 px still reads · 4 two to four frame loops for the key stickers, check: no seam · 5 full animated set (lookup), check: every loop closes and stays inside its cell · 6 text stickers in the person's language, check: the word reads at the smallest size. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **generator first**. Best for the art of each sticker, made from the character sheet with a transparent background where the model offers it. Not for the cut line, sizes or file packing: use the code route. Hosted route: character sheet > stickers (image from references, transparent) > cut line and pack in code. Chain: [render-box-character-sheet-from-references](../render-box-character-sheet-from-references/SKILL.md).

## Steps

1. **Fix the platform first:** it decides the canvas, the frame rate, the length and the file format.
2. **Draw the character sheet** in the chosen style and lock its palette in `src/palette.json`.
3. **Draw every sticker** from one program: the pose, the face, a prop, on a transparent ground.
4. **Rim and fit:** `image.die_cut {image, platform: "whatsapp", rim: 8}` per sticker (`frames` and `fps` for a loop, one steady rim from all its frames); `shadow: true` only if the style allows. Read `die_cut.json`: `fits` true, `pieces` 1, bytes under the limit; `cut.svg` is the die line of a printed sheet.
5. **Animate** the key stickers as loops: a period of exactly the frame count, so the frame after the last is the first.
6. **Check** each sticker with `sprite.flipbook`; read the set at small size with `image.sheet`. An animated GIF
   sticker or emote goes out through `video.gif` with `max_kb` at the platform's limit (gifsicle shrinks it, every
   frame kept); read `out/gif.json`'s step: past `lossy 80` look at the loop for speckle, and when the call fails at
   the limit lower fps or width rather than colours.
7. **Deliver:** `image.die_cut` writes each platform file (Telegram: static PNG or WebP; WhatsApp: WebP, static or animated); `media.transcode` makes video stickers; `sprite.pack` makes the sheet a streaming or game platform wants.
8. **Meet the byte limit without redrawing.** Run `image.png_shrink {image: "wave.png", max_bytes: 512000}` on each static PNG: oxipng rewrites the file losslessly and the call refuses any result whose decoded pixels differ. Read `out/shrunk.json`: `under_limit` false means the art itself is too heavy (fewer colours with `image.palette_lut`, or a smaller canvas), not that a stronger `level` will save it; `level` 6 saves only a few percent over 4. Keep `strip` `safe` so colour profiles stay. image.png_shrink is oxipng's lossless optimiser through pyoxipng 9.1.1.

## Add complexity in this order

1. Eight static stickers, one character, rim and palette.
2. Expressions and props.
3. Text stickers.
4. Two to four frame loops.
5. Full animated loops with squash and stretch.
6. Seasonal or themed extensions sharing the sheet.

## Sub-kinds

- **Messaging stickers:** 512 px, transparent, often animated.
- **Streaming emotes:** square, three sizes, must read at 28 px: big face, thick line, no thin text.
- **Die-cut print sheet:** the same art through `image.die_cut` (its `cut.svg` is the die line), laid out with `image.print_sheet` and converted through `image.print_export`.
- **Reaction set:** one word each, big type, the character beside it.
- **Pixel emotes:** a 28 or 32 px grid, palette locked, scaled by whole numbers.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Toon and cel (`toon-and-cel`) | core | Through blender.lineart_svg or drawn flat frames | nothing |
| Anime (`anime`) | core | Through drawn cel frames > image.anime_fx (speed lines, impact frames) | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | core | Through image.boil | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | core | Through puppet.render | nothing |
| Flat vector (`flat-vector`) | core | Through svg.render | nothing |
| Pixel art (`pixel-art`) | core | Through image.pixel_clean > image.palette_lock | nothing |
| Stylized 3D (`stylized-3d`) | works | Through blender.render (EEVEE on a GPU machine, soft toon light) | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Through blender.render (low poly, nearest filtering) | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Through blender.render (orthographic camera) | nothing |
| Hand-painted 3D (`hand-painted-3d`) | works | Through blender.render (painted textures, no lights baked) | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Through image.watercolour | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Through image.torn_edge (held on twos) | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Through image.hatch | nothing |
| Motion graphics (`motion-graphics`) | works | Through web.capture | nothing |
| Kinetic typography (`kinetic-typography`) | works | Through web.capture (type timeline) | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Through image.dither | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Through image.datamosh | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | Through blender.render (Cycles) | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Through blender.render (soft forms) | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Through blender.render (glass, caustics) | nothing |
| Shader and generative (`shader-and-generative`) | rare | Through glsl.render | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Through svg.strokes | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | Through image.palette_lut | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Through filmed plate > image.cutout | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | rare | Through blender.render (hard surface, accent lights) | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Through image.film_look (tape) or web.capture | nothing |
| Analog film and archive (`analog-film-and-archive`) | no | A film finish over moving pictures does not survive a small cut-out on a transparent ground. | not a use |
| Splat and scanned reality (`splat-and-scanned-reality`) | no | A scanned scene has no clean silhouette for a die-cut rim. | not a use |

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Bleed | `sprite.flipbook {border: 2}` | no drawing touches its cell border |
| Loop seam | `sprite.flipbook {loop: true}` | seam passes |
| Palette | `image.palette_lock` | no stray colours |
| Small size | `image.sheet` at the smallest size | each sticker still reads |
| Platform file | `image.die_cut` | `fits` true: size, byte limit, one rim piece, margin kept |

## Not available yet

- Telegram's animated stickers are WEBM or TGS files: `image.die_cut` writes its static stickers only; check a WEBM's size from the delivered file.
- Platform limits change: `image.die_cut` holds the limits its page states; for another platform pass `platform: "custom"` with that platform's own `size` and `max_kb`.
