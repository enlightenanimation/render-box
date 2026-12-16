# Worked source: Key art, poster and cover still, smallest useful version

Written, not run. Skill: `render-box-key-art-poster-and-cover-still`. This is the Flat vector and Limited palette
cell: a three-colour poster with a title, delivered as a portrait master, a square crop and a thumbnail.

## Source files in the world
- `poster.svg`: the whole poster as static SVG, 1200 by 1800 (2:3). Three declared colours: ink `#14213D`, paper
  `#F4EBD9`, accent `#E4572E`. The top 30 % is kept calm for the title; text is real text in two sizes.
- `brief.json` (to write first, not included): goal, style, the three checks below, and the palette.

## Recipe of calls, in order
1. `measure.layout` with `layout: poster.svg`, `expect: ["LAST LIGHT", "A SHORT FILM"]`, `min_contrast: 4.5`,
   `safe_margin: 0.04`, `background: "F4EBD9"`. Run it before any pixels: it reads the SVG's own rect and text
   elements and fails on text cut off, overlap, small type or low contrast.
2. `svg.render` of `poster.svg` to PNG at 1200 by 1800. Parameters (row read 13 Dec): `svg` (the input file), `width`, `height` or `zoom`, `format` "png" or "pdf"; output `out/image.png` (resvg) or `out/image.pdf` (librsvg). The PDF is the print deliverable.
3. `image.edit` on the PNG, once per variant: `crop` to the square that keeps title and sun (for example 1200 by 1200
   from y = 120), and `resize` to a 160 px wide thumbnail. Output must stay under 8192 px.
4. `image.sheet` of master, square and thumbnail on one page for review.
5. `sandbox.run` (python): count each palette colour's share of the master PNG and the share of off-palette pixels
   (anti-aliased edges). No operation gives this reading today.
6. `media.probe` on each deliverable for size and format.

## The three checks
1. Title present and readable: step 1 passes with contrast at least 4.5:1 and nothing inside the 4 % margin.
2. Palette: at least 95 % of pixels within Delta E 5 of the three colours; accent share 3 to 10 % (step 5).
3. Thumbnail: at 160 px wide the title's height is at least 6 % of the short side, and the hill and sun are still
   distinct shapes (a vote, since no operation measures silhouette legibility).

## Add complexity, in order
1. Texture: paper grain at 5 % and 1 to 2 px misregistration between ink layers (see the screen print sub-look).
2. A rendered hero in place of the vector shapes: `blender.render` still at 3600 by 5400, mapped onto the palette.
3. Variants: colourways from the same SVG by swapping the three hex values; store capsule crops.

## Marked unverified
The fonts on the render machine ("DejaVu Sans" is the documented default for `drawtext`, not confirmed for
`svg.render`); `measure.text_match` is not used because it does not read text.
