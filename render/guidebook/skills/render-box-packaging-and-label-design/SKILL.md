---
name: render-box-packaging-and-label-design
description: Make packaging or a label as a print-ready flat dieline - panels, bleed, folds, live text, barcode area - and 3D mockups made from that same flat. Use it for "a label for our wine bottle", "a box design for my product", "a coffee bag design", "a print-ready dieline with mockups". Not for a moving commercial (render-box-product-ad) or a poster or cover (render-box-key-art-poster-and-cover-still).
---

# Packaging and label design

Use it when the deliverable is the printed pack itself. A film selling the product goes to `render-box-product-ad`; a poster or cover still to `render-box-key-art-poster-and-cover-still`.

## What done looks like

- The flat as SVG and PDF at the printer's size, with 3 mm bleed, fold and cut lines on their own layers, and live text.
- Required text present and legible: product name, net quantity, ingredients or contents, barcode area, recycling marks as supplied.
- Text passes the layout check inside each panel's safe zone; small print at least the stated legal size.
- Mockups rendered from the same flat: front, three-quarter and back.

## Define the look first

1. **`brief.md`:** the product, the shelf it sits on, the pack form and size, the printer's dieline if given.
2. **`copy.json`:** every line of required text exactly as supplied.
3. **`look.json`:** the style, at most 5 colours (spot colours named), one display face and one text face.
4. **From the person:** logo, the dieline or pack dimensions, legal text, barcode number.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Limited palette and noir, a coffee bag: goal: the bag reads as a dark roast from three metres and every legal line is legible · look: two inks and kraft, a bold condensed display face, a serif for the copy, the front panel a single large mark · fixed: the dieline, the required copy and the barcode area · checks: `measure.layout` on the flat with each panel's safe zone, 6 pt small print, contrast 4.5; required lines expected; then seen: the front reads at shelf distance · judge at: the flat, and the front mockup at 0 seconds · trial limit: 3 branches a rung, 10 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-packaging-and-label-design`; the style file, here `docs/styles/limited-palette-and-noir.md`; `render-box-documents-diagrams` (for `svg.render`); `render-box-blender` (for the mockups); `render-box-vision-measure` (for `measure.layout`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with packaging and label design"}`; `docs_list {q: "what number passes for packaging and label design"}`; `docs_list {q: "what should I do first on packaging and label design"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/copy.json` · `src/flat.svg` · `src/mockup.py` · `assets/logo.svg`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `svg.render` of `src/flat.svg` at print size, as saved in the recipe; it writes the flat as PNG and PDF. To change a take, edit the source and save a new version, never new arguments.
**Judge.** On the flat: `measure.layout` on `src/flat.svg` (each panel's safe zone, overlap, minimum size of small print, contrast, every required line of `src/copy.json` expected); on the front mockup at 0 seconds, the label reads at thumbnail size. Then look. Compare with the parent. A fail names its cause and the direction of the next change.
**Ladder.** 1 dieline with panels and copy in grey, check: every required line appears in its panel · 2 type and hierarchy, check: `measure.layout` passes; small print at legal size · 3 palette and artwork in the style (lookup), check: contrast passes; at most 5 inks · 4 print export with bleed, check: bleed 3 mm; live text in the PDF · 5 3D mockups from the flat (lookup), check: the mockup texture is the approved flat · 6 range variants, check: each variant passes the same checks. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: a print-ready dieline with bleed and live text. Not for a generator: a generated illustration may fill a panel.

## Steps

1. **Draw the dieline** as SVG layers: cut, fold, bleed, safe zones; one panel a group. A laser-cut or card box with finger joints (tray, display, gift box) can come from `boxes` in a `sandbox.run` bash entry (`boxes ClosedBox --x --y --h --thickness --burn 0 --output out/box.svg`, inside sizes in mm); read each panel's size back from the SVG against the stated box before artwork. A folding carton with glue flaps is drawn by hand as above.
2. **Place the required copy** from `src/copy.json` before any artwork.
3. **Design the front panel** first at shelf distance, then the rest.
4. **Check the flat** with `measure.layout`.
5. **Export** with `svg.render` and `image.print_export` (stated profile, bleed kept).
6. **Mock up** with `blender.render` using the flat as the texture; lay the views out with `image.sheet`.
7. **Barcode:** in the `web.snapshot` page that sets the flat, load `vendor/JsBarcode.all.min.js` and draw the supplied number into an inline `<svg>`: `JsBarcode(svg, '590123412345', {format: 'EAN13', width: 2, height: 60, valid: ok => ...})`. Give EAN-13 the twelve digits and let the library add the check digit; if the person supplied thirteen, the last must equal the GS1 check digit or `valid` reports false and nothing is drawn: stop and ask. Keep the bars black on white, the quiet zone (11 modules left, 7 right) clear of art, and never scale the bars below 80 percent.

## Add complexity in this order

1. Dieline and copy in grey.
2. Type and hierarchy.
3. Palette and artwork.
4. Print export with bleed.
5. 3D mockups.
6. Range variants and shelf line-up.

## Sub-kinds

- **Folding box:** six panels and flaps, the front read first.
- **Bottle or can label:** wrap width from the diameter, the seam at the back.
- **Pouch or bag:** gusset panels, a window if asked.
- **Range:** one system, a colour a flavour.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | A main route: printed artwork with exact copy, mocked up from the flat. Style step: blender.render (lit studio scene). | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | core | A main route: printed artwork with exact copy, mocked up from the flat. Style step: image.watercolour. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | core | A main route: printed artwork with exact copy, mocked up from the flat. Style step: image.torn_edge. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | core | A main route: printed artwork with exact copy, mocked up from the flat. Style step: image.boil. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | core | A main route: printed artwork with exact copy, mocked up from the flat. Style step: image.hatch. | nothing |
| Flat vector (`flat-vector`) | core | A main route: printed artwork with exact copy, mocked up from the flat. Style step: svg.render. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | core | A main route: printed artwork with exact copy, mocked up from the flat. Style step: svg.strokes. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | core | A main route: printed artwork with exact copy, mocked up from the flat. Style step: image.palette_lock. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | A main route: printed artwork with exact copy, mocked up from the flat. Style step: glsl.render (scanlines and bloom). | nothing |
| Stylized 3D (`stylized-3d`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: blender.render (stylized materials). | nothing |
| Toon and cel (`toon-and-cel`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: blender.render (toon shading). | nothing |
| Anime (`anime`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: image.anime_fx on the rendered frames. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: kit.isometric. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: puppet.render. | nothing |
| Motion graphics (`motion-graphics`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: web.capture (eased motion page). | nothing |
| Kinetic typography (`kinetic-typography`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: web.capture (type moved on word times). | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: blender.render (glass and liquid shaders). | nothing |
| Pixel art (`pixel-art`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: image.pixel_clean. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: image.dither. | nothing |
| Shader and generative (`shader-and-generative`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: glsl.render. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Works as the artwork's look; the copy and dieline stay exact. Style step: image.film_look. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (low-poly, nearest-neighbour textures). | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. Style step: model.bake > blender.render. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (abstract forms). | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Rare for this project type; no worked example was found. Style step: image.datamosh. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rare for this project type; no worked example was found. Style step: video.corner_pin (graphics tracked onto supplied footage). | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. Style step: splat.camera_path. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (hard-surface). | nothing |

## Sound

None.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Bleed | flat.svg | 3 mm |
| Small print | `measure.layout` `min_font_px` | the stated legal size, 6 pt by default |
| Inks | look.json | at most 5 |
| Contrast | `measure.layout` `min_contrast` | at least 4.5 |

## Not available yet

- A spot-colour separation check: colours are named, not measured on plates.

## QR codes (image.qrcode)

When a card, a label, a package or an end card needs a scannable code, make it with `image.qrcode` (`texts`: one image.qrcode draws the code with the qrcode 8.2 package.
string a code, up to 256 in one call, so a whole deck's codes come from one call), then place `out/qr/NNNN.svg` (print
and layout) or the PNG in the page. Keep the quiet zone (`border` 4), keep the code dark on light, and use `error` "H"
when a logo or wear will cover part of it. Check: `out/qr.json` gives `modules_wrong` 0 for every code, and one code
of the final print or frame is read back by a phone or a reader before you ship. Pitfalls: a code under about 2 cm
printed, or one scaled without whole-pixel modules, does not scan; a code inverted (light on dark) fails many readers.
