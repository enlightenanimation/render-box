---
name: render-box-brand-identity-and-style-guide
description: Make a brand identity and its guidelines: logo lockups and clear space, a palette with measured contrast pairs, a type scale, icons and usage rules, as a guidelines PDF and an asset kit. Use it for "brand guidelines for our startup", "a brand book", "a logo system with usage rules", "colours and fonts for my brand". Not for an animated logo (render-box-title-and-logo-sting), app screens and components (render-box-ui-screen-and-design-system) or a poster (render-box-key-art-poster-and-cover-still).
---

# Brand identity and style guide

Use it when the deliverable is the identity and the rules for using it. A moving logo goes to `render-box-title-and-logo-sting`; app screens and components to `render-box-ui-screen-and-design-system`; one poster to `render-box-key-art-poster-and-cover-still`.

## What done looks like

- Logo lockups (horizontal, stacked, mark only) as SVG, each with clear space and minimum size stated.
- A palette of at most 6 colours with HEX, RGB and CMYK, and a table of text-on-background pairs that pass contrast 4.5.
- A type scale in at most 5 steps, an icon set on one grid, and do and don't examples.
- A guidelines PDF and a zipped asset kit (SVG, PNG, PDF) whose files match the pages.

## Define the look first

1. **`brief.md`:** the company, the audience, three words the brand should feel like, where it appears most.
2. **`brand.json`:** palette, type scale, spacing unit, logo sizes - the one source every page reads.
3. **`look.json`:** the style the identity is drawn in.
4. **From the person:** name, existing marks, fonts they own, colours they must keep.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Flat vector, a fintech startup: goal: a designer can apply the brand without asking a question · look: a geometric mark, a navy and two accents, one grotesque in 5 steps, 8 px spacing unit, icons on a 24 px grid · fixed: the name and any colour the person must keep · checks: `measure.layout` on every guidelines page with a 5 % margin, 12 px minimum text, contrast 4.5 for every listed pair; then seen: the mark reads at 16 px · judge at: every page of the PDF · trial limit: 3 branches a rung, 10 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-brand-identity-and-style-guide`; the style file, here `docs/styles/flat-vector.md`; `render-box-documents-diagrams` (for `typst.compile` and `svg.render`); `render-box-vision-measure` (for `measure.layout`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with brand identity and style guide"}`; `docs_list {q: "what number passes for brand identity and style guide"}`; `docs_list {q: "what should I do first on brand identity and style guide"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/brand.json` · `src/logo/` · `src/pages/` · `src/guide.typ`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `typst.compile` of `src/guide.typ`, as saved in the recipe; it reads `src/brand.json` and the logo files and writes the guidelines PDF. To change a take, edit the source and save a new version, never new arguments.
**Judge.** On every page: `measure.layout` on the page SVG (margin, overlap, minimum size, contrast, the page title expected); every listed colour pair's contrast measured at 4.5 or more; the logo at its stated minimum size still reads. Then look. Compare with the parent at the same pages. A fail names its cause and the direction of the next change.
**Ladder.** 1 logo options in black at three sizes, check: the mark reads at 16 px · 2 palette and contrast table, check: every listed pair passes 4.5 · 3 type scale and spacing (lookup), check: at most 5 steps; `measure.layout` passes · 4 icons and do and don't pages, check: icons on one grid · 5 guidelines PDF, check: page count and live text · 6 asset kit export, check: every file named in the PDF exists in the kit. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: vector marks, palette and type scale must be exact. Not for a generator: generated mood images may sit in the guide.

## Steps

1. **Write `src/brand.json` first:** palette, type steps, spacing unit, logo sizes; every page reads it.
2. **Draw the mark** as SVG; test it at 16, 32 and 256 px with `svg.render`.
3. **Build the palette** and the contrast table from `src/brand.json`; drop any pair under 4.5.
4. **Set the pages** as SVG in `src/pages/` and check each with `measure.layout`.
5. **Compile** the guidelines with `typst.compile`.
6. **Export the kit** with `svg.render` (PNG sizes) and `image.print_export` (CMYK PDF).

## Add complexity in this order

1. The mark in black at three sizes.
2. Palette with the contrast table.
3. Type scale and spacing.
4. Icons and do and don't.
5. Guidelines PDF.
6. Asset kit, social templates and a motion note.

## Sub-kinds

- **Starter identity:** mark, palette, type, one page.
- **Full guidelines:** 12 to 30 pages with applications.
- **Refresh:** the old and new side by side, migration rules.
- **Sub-brand:** inherits the parent's type and spacing.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | core | A main route: a mark and rules drawn in the style. Style step: image.boil. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | core | A main route: a mark and rules drawn in the style. Style step: image.hatch. | nothing |
| Flat vector (`flat-vector`) | core | A main route: a mark and rules drawn in the style. Style step: svg.render. | nothing |
| Motion graphics (`motion-graphics`) | core | A main route: a mark and rules drawn in the style. Style step: web.capture (eased motion page). | nothing |
| Kinetic typography (`kinetic-typography`) | core | A main route: a mark and rules drawn in the style. Style step: web.capture (type moved on word times). | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | core | A main route: a mark and rules drawn in the style. Style step: svg.strokes. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | core | A main route: a mark and rules drawn in the style. Style step: image.palette_lock. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | A main route: a mark and rules drawn in the style. Style step: glsl.render (scanlines and bloom). | nothing |
| Stylized 3D (`stylized-3d`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: blender.render (stylized materials). | nothing |
| Toon and cel (`toon-and-cel`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: blender.render (toon shading). | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: kit.isometric. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: image.watercolour. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: image.torn_edge. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: blender.render (abstract forms). | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: blender.render (glass and liquid shaders). | nothing |
| Pixel art (`pixel-art`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: image.pixel_clean. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: image.dither. | nothing |
| Shader and generative (`shader-and-generative`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: glsl.render. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: image.datamosh. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: image.film_look. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Works as the identity's look; contrast and minimum sizes stay measured. Style step: blender.render (hard-surface). | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (lit studio scene). | nothing |
| Anime (`anime`) | rare | Rare for this project type; no worked example was found. Style step: image.anime_fx on the rendered frames. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (low-poly, nearest-neighbour textures). | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. Style step: model.bake > blender.render. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Rare for this project type; no worked example was found. Style step: puppet.render. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rare for this project type; no worked example was found. Style step: video.corner_pin (graphics tracked onto supplied footage). | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. Style step: splat.camera_path. | nothing |

## Sound

None; a sonic logo, if asked, goes to `render-box-sound-synthesis`.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Contrast pairs | `measure.layout` `min_contrast` | at least 4.5 |
| Minimum text | `measure.layout` `min_font_px` | 12 px |
| Palette | brand.json | at most 6 colours |
| Type steps | brand.json | at most 5 |

## Accessible palettes (Leonardo)

Build the palette's tints from the brand colour by contrast, not by eye: a `sandbox.run` node entry imports Leonardo
1.1.0 (Adobe, Apache-2.0) from `/opt/tools/nodekit/node_modules/@adobe/leonardo-contrast-colors/index.js`, makes a
`BackgroundColor` for the page grey and a `Color` per brand colour with `ratios` such as `[3, 4.5, 7]`, and reads
`new Theme({colors, backgroundColor, lightness}).contrastColors`. Print each value beside its ratio on the guide's
colour page. Check every text pair with the WCAG 2 formula yourself: body text at 4.5 or more, large text at 3.

## Not available yet

- A trademark search: the mark is not checked against registered marks.
- Font licensing: fonts must be open or owned by the person.

## Exact grid sheets as SVG (satori)

For a style-guide sheet, card grid or UI board as vector, run a `sandbox.run` node script that imports satori from `/opt/tools/weblibs/node_modules/satori/dist/index.js`, builds rows of flex boxes with `gap` (satori has flexbox, not CSS grid) and a font read from `/usr/share/fonts` (TTF or OTF), and writes the SVG. Boxes land on whole pixels; check positions in the SVG against the stated grid. Source: https://github.com/vercel/satori (MPL-2.0).
