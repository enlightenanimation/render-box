---
name: render-box-card-game-deck
description: A deck of playing or trading cards from a card list: one template, art for each card, names, costs and rules text that fit, card backs and print-ready sheets with bleed. Use it for "card game", "trading card", "card deck", "playing cards", "tcg cards". Not for: a playable digital game, a single poster, a sticker set, or a slide deck.
---

# Card game deck

Use it when someone wants a deck of playing or trading cards from a card list: one template, art for each card, names, costs and rules text that fit, card backs and print-ready sheets with bleed. Not for a playable digital game, a single poster, a sticker set, or a slide deck.

## What done looks like

- Poker size 63x88 mm (or tarot 70x120 mm) with 3 mm bleed and a 3 mm safe line, at 300 dpi.
- One template: frame, name, cost, type line, rules box, art window; every card from one card list.
- Card backs, and print sheets of 9 or 18 cards with crop marks, plus single PNGs for digital play.
- Checks passed: the longest name and the longest rules text fit inside the safe line at the minimum size; contrast at least 4.5.

## Define the look first

- **`cards.csv`:** one row a card: name, cost, type, rules text, art brief, rarity.
- **`template.svg`:** the frame with named slots.
- **From the person:** the card list, the game's look, the card size, the print shop's rules.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code: goal · look (the style file's palette, line, texture and motion values) · fixed (what the person supplied) · checks (measured, then seen) · judge at (fixed frames or items) · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-card-game-deck`; the style file; the pages of the ops named here. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with card game deck"}`; `docs_list {q: "what number passes for card game deck"}`; `docs_list {q: "what should I do first on card game deck"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/cards.csv` · `src/template.svg` · `src/deck.py`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `sandbox.run {runtime: "python", entry: "src/deck.py"}`: every card as an SVG from the template and the card list. To change a take, edit the source and save a new version, never new arguments.
**Judge.** `measure.layout` on the card with the longest name and on the card with the longest rules text (`safe_margin` from bleed plus safe line, `min_font_px: 28` at 300 dpi); `image.sheet` of the deck, then look. Compare with the parent. A fail names its cause and the direction of the next change.
**Ladder.** 1 template with placeholder art, check: the longest name and rules fit (`measure.layout`) · 2 art for three cards in the style (lookup), check: art window filled, nothing important under the frame · 3 all cards, check: every card passes `measure.layout` · 4 rarity marks and icons, check: icons read at 100 percent · 5 card backs and print sheets (lookup), check: `image.print_export` CMYK at 300 dpi · 6 digital singles, check: `media.verify` sizes. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for the art of each card. Not for the template, names, numbers or rules text: use the code route. Hosted route: card art (image from references or text) > template fill in code.

## Steps

1. **Read the card list** and find the longest name, the longest rules text and the most icons: those cards set the template.
2. **Draw the template** as SVG with named slots and the bleed and safe lines on a guide layer.
3. **Make the art** in the chosen style, one brief a card, at the art window's size at 300 dpi.
4. **Fill** every card from `src/cards.csv`; shrink text to fit only down to the minimum, then wrap, then flag the card.
5. **Check** the worst cards with `measure.layout` and the whole deck with `image.sheet`.
6. **Print:** `svg.render` each card at trim plus bleed, then `image.print_sheet {images, card_mm: [63, 88], bleed_mm: 3, sheet: "a4"}` lays them on sheets with crop marks (`back` adds mirrored back sheets; `gutter_mm: 0` butts nine poker cards on A4); its `sheets.pdf` is the print-and-play file, and each page goes through `image.print_export` to CMYK for a press.
7. **Check the sheet:** in `sheets.json`, cards a sheet and the deck's sheet count match the plan, every mark's offset is at least the bleed, and the trim boxes equal the card size; then look at page one at full size: no mark touches art, no white sliver inside a trim box.

## Add complexity in this order

1. Text-only prototype cards from the list.
2. The template with frame and icons.
3. Art for the key cards.
4. Art for every card.
5. Rarity treatments (foil-look borders).
6. Backs, boxes and print sheets.

## Sub-kinds

- **Trading card game:** cost, type, rules box, rarity.
- **Tarot:** 78 cards, tall, art-led, small title.
- **Party game:** big words, few colours.
- **Board game components:** cards plus tokens on the same print sheet.
- **Pixel deck:** art on a grid, scaled by whole numbers.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Anime (`anime`) | core | Through drawn cel frames > image.anime_fx (speed lines, impact frames) | nothing |
| Hand-painted 3D (`hand-painted-3d`) | core | Through blender.render (painted textures, no lights baked) | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | core | Through image.watercolour | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | core | Through image.hatch | nothing |
| Flat vector (`flat-vector`) | core | Through svg.render | nothing |
| Pixel art (`pixel-art`) | core | Through image.pixel_clean > image.palette_lock | nothing |
| Photoreal 3D (`photoreal-3d`) | works | Through blender.render (Cycles) | nothing |
| Stylized 3D (`stylized-3d`) | works | Through blender.render (EEVEE on a GPU machine, soft toon light) | nothing |
| Toon and cel (`toon-and-cel`) | works | Through blender.lineart_svg or drawn flat frames | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Through blender.render (low poly, nearest filtering) | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Through blender.render (orthographic camera) | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Through image.torn_edge (held on twos) | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Through image.boil | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Through image.dither | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Through svg.strokes | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Through image.palette_lut | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Through blender.render (hard surface, accent lights) | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Through puppet.render | nothing |
| Motion graphics (`motion-graphics`) | rare | Through web.capture | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Through blender.render (soft forms) | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Through blender.render (glass, caustics) | nothing |
| Shader and generative (`shader-and-generative`) | rare | Through glsl.render | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Through image.datamosh | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | Through image.film_look | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Through image.film_look (tape) or web.capture | nothing |
| Kinetic typography (`kinetic-typography`) | no | Moving type has no place on a printed card. | not a use |
| Footage with VFX (`footage-with-vfx`) | no | A filmed plate is a moving picture, and a card is a still print. | not a use |
| Splat and scanned reality (`splat-and-scanned-reality`) | no | A scanned scene gives no controlled art for a card window. | not a use |

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Fit | `measure.layout` on the worst cards | inside bleed plus safe line, at least 28 px at 300 dpi |
| Contrast | `measure.layout {min_contrast: 4.5}` | at least 4.5 |
| Print | `image.print_export` | CMYK, 300 dpi, 3 mm bleed |
| Sheets | `image.print_sheet` | marks outside the grid, offset at least the bleed; gutter 0 or twice the bleed |
| Count | card list vs files | one file a row |

## Not available yet

- Pitfall, not a gap: a face rendered at the trim alone gets a mirrored bleed from `image.print_sheet`; render the art past the trim when a mirrored edge would show (a border, text near the edge).
- No foil or spot-varnish separation: deliver it as an extra black-and-white layer the print shop names.

## QR codes (image.qrcode)

When a card, a label, a package or an end card needs a scannable code, make it with `image.qrcode` (`texts`: one
string a code, up to 256 in one call, so a whole deck's codes come from one call), then place `out/qr/NNNN.svg` (print
and layout) or the PNG in the page. Keep the quiet zone (`border` 4), keep the code dark on light, and use `error` "H"
when a logo or wear will cover part of it. Check: `out/qr.json` gives `modules_wrong` 0 for every code, and one code
of the final print or frame is read back by a phone or a reader before you ship. Pitfalls: a code under about 2 cm
printed, or one scaled without whole-pixel modules, does not scan; a code inverted (light on dark) fails many readers.
