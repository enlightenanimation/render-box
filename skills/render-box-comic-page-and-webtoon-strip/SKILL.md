---
name: render-box-comic-page-and-webtoon-strip
description: Still sequential art: a printed comic page, a newspaper strip or a vertical scrolling webtoon episode, with panels, gutters, balloons and lettering, delivered for print or for the scroll. Use it for "comic page", "comic strip", "webtoon", "webtoon episode", "manga page". Not for: an animated comic with camera moves, a single illustration, or a storyboard for a film.
---

# Comic page and webtoon strip

Use it when someone wants still sequential art: a printed comic page, a newspaper strip or a vertical scrolling webtoon episode, with panels, gutters, balloons and lettering, delivered for print or for the scroll. Not for An animated comic with camera moves, a single illustration, or a storyboard for a film.

## What done looks like

- Print page: 6.625x10.25 inch trim with 0.125 inch bleed at 600 dpi line art or 300 dpi colour; strip: 3 or 4 panels; webtoon: 800 px wide, delivered in slices of at most 1280 px tall.
- Panels in reading order, gutters of equal width, balloons in reading order that never cross a gutter or a face.
- Lettering at least 7 pt in print, 28 px on a 800 px webtoon slice.
- Checks passed: no balloon overlaps another, all text inside the safe line, contrast of text at least 4.5.

## Define the look first

- **`script.md`:** pages or scroll beats, panels, balloons in reading order.
- **`layout.json`:** the page or scroll grid: panel boxes, gutters, the safe line.
- **From the person:** the script or story, the format (print, strip or webtoon), the art style, the reading direction.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code: goal · look (the style file's palette, line, texture and motion values) · fixed (what the person supplied) · checks (measured, then seen) · judge at (fixed frames or items) · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-comic-page-and-webtoon-strip`; the style file; the pages of the ops named here. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with comic page and webtoon strip"}`; `docs_list {q: "what number passes for comic page and webtoon strip"}`; `docs_list {q: "what should I do first on comic page and webtoon strip"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/script.md` · `src/layout.json` · `src/page.py`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `sandbox.run {runtime: "python", entry: "src/page.py"}`: each page or slice as an SVG with art placed and balloons as live text, then `svg.render`. To change a take, edit the source and save a new version, never new arguments.
**Judge.** Every page or slice: `measure.layout` with `min_font_px` for the format and `safe_margin` for the trim; an `image.sheet` of all pages, then look. Compare with the parent page by page. A fail names its cause and the direction of the next change.
**Ladder.** 1 thumbnails: boxes and balloons on grey, check: `measure.layout` passes · 2 pencils: art in the panels (lookup), check: balloons still clear of faces · 3 inks and flats in the style, check: palette within the style's values · 4 lettering and sound effects, check: text at least the minimum size · 5 colour and tone (lookup), check: text contrast at least 4.5 · 6 delivery: print export or scroll slices, check: `media.verify` or the page sizes. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for panel art from the character sheet. Not for panel layout, lettering or balloons: use the code route. Hosted route: character sheet > panel art (image from references) > layout and lettering in code. Chain: [render-box-character-sheet-from-references](../render-box-character-sheet-from-references/SKILL.md).

## Steps

1. **Fix the format:** trim, bleed and safe line for print; width and slice height for the scroll.
2. **Thumbnail** every page as boxes and balloon positions in `src/layout.json`; balloons go top-left to bottom-right (or right to left for manga).
3. **Make the art** for each frame of the page in the chosen style, at the final size or larger.
4. **Letter:** `comic.balloons {layout: "src/layout.json", direction: "ltr"}` (`rtl` for manga, `vertical` for a strip) places every line's balloon in its panel, points its tail at the speaker and writes `balloons.svg` with live lettering to lay over the art. Read `balloons.json` first: `panel_order` as the script, `order_ok` true, no overlaps, no covered speaker or `keep_out` face; a line named in `problems` needs fewer words or a bigger panel, not a smaller font.
5. **Check** each page with `measure.layout`; fix overlap and size before colour.
6. **Deliver:** `image.print_export` for print (CMYK, 300 or 600 dpi) or `web.pdf` for a file; slices for the scroll by `sandbox.run`.
7. **Hand-drawn borders and fills (optional):** in a `web.snapshot` page load `vendor/rough.js`, make one `rough.generator()` and make every panel border with `generator.rectangle(x, y, w, h, {roughness: 1, bowing: 1, seed})` and a fixed `seed` per panel, so every render of the page repeats; write `generator.toPaths(drawable)` into the page's SVG. At roughness 1 the drawn line strays at most about 2.5 px from the true border (measured on a 400 x 200 px box), so keep gutters at least 4 px wider than the clean layout needs; balloons and lettering stay clean SVG on top.

## Add complexity in this order

1. A three-panel strip in black and white.
2. A full page with varied panel sizes.
3. Lettering, sound effects and captions.
4. Flat colour.
5. Rendered colour and tone.
6. A full webtoon episode of 40 to 60 slices.

## Sub-kinds

- **Newspaper strip:** 3 or 4 panels, a beat each, punchline in the last.
- **American page:** 5 to 7 panels, left to right.
- **Manga page:** right to left, screentone (`image.dither`).
- **Webtoon:** one panel wide, white space as time, colour throughout.
- **Graphic novel spread:** two pages read as one.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Toon and cel (`toon-and-cel`) | core | Through blender.lineart_svg or drawn flat frames; a soft or Cycles render gets its tones and ink from image.cel_ink | nothing |
| Anime (`anime`) | core | Through drawn cel frames, or a render through image.cel_ink, > image.anime_fx (speed lines, impact frames) | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | core | Through image.watercolour | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | core | Through image.boil | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | core | Through image.hatch | nothing |
| Flat vector (`flat-vector`) | core | Through svg.render | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | core | Through image.dither | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | core | Through image.palette_lut | nothing |
| Stylized 3D (`stylized-3d`) | works | Through blender.render (EEVEE on a GPU machine, soft toon light) | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Through blender.render (orthographic camera) | nothing |
| Hand-painted 3D (`hand-painted-3d`) | works | Through blender.render (painted textures, no lights baked) | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Through image.torn_edge (held on twos) | nothing |
| Pixel art (`pixel-art`) | works | Through image.pixel_clean > image.palette_lock | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Through svg.strokes | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Through image.film_look | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Through blender.render (hard surface, accent lights) | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | Through blender.render (Cycles) | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Through blender.render (low poly, nearest filtering) | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Through puppet.render | nothing |
| Kinetic typography (`kinetic-typography`) | rare | Through web.capture (type timeline) | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Through blender.render (glass, caustics) | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Through image.datamosh | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Through filmed plate > image.cutout | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Through image.film_look (tape) or web.capture | nothing |
| Motion graphics (`motion-graphics`) | no | Motion graphics is a way of moving things, and a page does not move. | not a use |
| Abstract 3D motion design (`abstract-3d-motion-design`) | no | This look has no characters or story by design. | not a use |
| Shader and generative (`shader-and-generative`) | no | A generated field has no panels or speakers. | not a use |
| Splat and scanned reality (`splat-and-scanned-reality`) | no | A scanned scene cannot be drawn into panels as it is. | not a use |

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Overlap and size | `measure.layout` | no overlap; at least 28 px (scroll) or 7 pt (print) |
| Balloons | `comic.balloons` | `order_ok` true; tails within 1 degree of their speakers; nothing covered |
| Contrast | `measure.layout {min_contrast: 4.5}` | at least 4.5 |
| Print file | `image.print_export` | CMYK at 300 dpi or more |
| Slices | page sizes | 800 px wide, at most 1280 px tall |

## Not available yet

- Pitfall, not a gap: `comic.balloons` places by rule, not taste; mark faces and the panel's subject as `keep_out` boxes, or a balloon can sit on them.
- No comic-font kerning or hyphenation op: use `font.bitmap` only for pixel fonts and keep line breaks in the script.
