---
name: render-box-image-convert-vector
description: Convert, resize and blur images with image.convert (libvips), lay many pictures on one labelled sheet with image.sheet (Pillow), rasterise or convert SVG with svg.render (resvg, librsvg), and trace a raster to vectors with svg.trace (vtracer) on Render Box. Load it before you change an image format or size, make a thumbnail ladder, look at many frames at once, turn an SVG into PNG or PDF, or vectorise flat artwork.
---

# Image conversion and vectors on Render Box

Read `render-box` first for the call flow. Three one-input ops cover most image plumbing. Each returns one file and takes `items` (up to 64 variants in one call, one machine each), so send a whole ladder as one call.
`image.sheet` is the one that takes many pictures: up to 64 on one sheet, with a JSON of where each one sits.
Frames are film, not slides: these ops move pixels and paths; they do not decide what is on a film frame.

## Pick the op

| Job | Op | Output |
| --- | --- | --- |
| Change format, size, quality, or blur a placeholder | `image.convert` | `out/image.<format>` |
| SVG to PNG at a size, or SVG to PDF | `svg.render` | `out/image.png` or `out/image.pdf` |
| Flat artwork (logo, icon, drawing) back to vectors | `svg.trace` | `out/trace.svg` |
| Many pictures on one labelled sheet, to look at them together | `image.sheet` | `out/sheet.png` or `.jpg`, and `out/sheet.json` |
| A model's "pixel art" made real: its grid found, one colour a cell, at 1x | `image.pixel_clean` | `out/pixel.png` (or `out/frames/`), `out/preview.png`, `out/pixel.json` |

## The fastest correct paths

1. **Resize and re-encode.** `image.convert {image: "in.png", format: "webp", width: 512, quality: 82}`. Formats:
   `png`, `jpeg`, `webp`, `avif`, `tiff`, `gif`. Give `width` or `height` alone to keep the aspect. Give both and
   choose `fit`: `contain` (default, inside the box), `cover` (fills the box, cropped to the most interesting part),
   `fill` (stretched). `blur_sigma` (0.1 to 100) blurs after the resize, in output pixels: a small blurred placeholder.
2. **A ladder.** One call with `params: {image, format}` and `items: [{width: 256}, {width: 512}, {width: 1024}]`.
3. **SVG to PNG.** `svg.render {svg: "logo.svg", width: 1024}`, or `{zoom: 2}` to scale by a factor (0.1 to 16).
   SVG to PDF: `{svg, format: "pdf"}`. Send every image the SVG links as an input too; a font sent as an input is not loaded, so turn text into outlines first.
4. **Trace flat art.** `svg.trace {image: "mark.png", colormode: "binary", mode: "spline"}`. Inputs may be png, jpg,
   jpeg, webp, bmp or gif. Raise `filter_speckle` (0 to 128) to drop dust, lower `color_precision` (1 to 8, the bits kept per colour channel) to merge
   colours, `path_precision` (0 to 8) to set the digits kept in each path.
5. **A sheet to look at.** `image.sheet {images: ["s01.png", "s02.png"], labels: ["1 the duck lands", "2 rain"]}`.
   Pictures may be png, jpg, jpeg, webp, bmp, gif or tiff. One label a picture or none, on two lines, the first
   filled before the second: it wraps at spaces and breaks a long name, or Chinese, Japanese and Korean, where the line
   is full. Labels are DejaVu Sans Bold, or Noto Sans CJK Bold for all of them once any has CJK. Before the run each
   label is laid out from tables of the two fonts' widths: one that cannot fit two lines whole is refused, saying how
   many characters to cut, and so is one with an emoji. At `cell` 256 (the type grows with the cell above it) two
   lines hold about 67 lowercase characters (81 when the sheet has CJK) or 38 CJK; at 128, 44 (54) or 24; at 64,
   22 (27) or 12. A character beyond Latin, Latin-1, Latin Extended-A, common punctuation and CJK counts as the
   widest glyph, so its label can be refused though it would fit. Kerning, left out of the tables, can widen a line a
   pixel or two: a label that close to the edge can still end in "…", and `out/sheet.json` marks it `label_cut: true`.
   `columns` 1 to 16 (default 8, never more than the pictures), `cell` 64 to 1024 px (default 256).
   Each picture sits whole in its cell, at its own shape.
   `mode: "pairs"` takes an even count in (before, after) order and keeps each pair on one row, with a wider gap
   between pairs and between rows: 4 columns by default (two pairs a row), and `columns` must be even.
   For a model to look at, ask `format: "jpeg"`: a 40-picture PNG is several MB, the JPEG about a fifth of that.
   `out/sheet.json` gives each cell's `box` and its `picture` box inside it, by input name and label.

6. **Pixel art from an image model.** `image.pixel_clean {frames: ["sprite.png"]}` (mode `recover`, the default)
   finds the grid the model drew on, uneven cells included, and writes the art at 1x with one colour a cell and stray
   colours merged. Name several frames of one size for an animation: they get one grid and one palette, so nothing
   shimmers. `colors` asks a count, `palette` names the colours (`#rrggbb`). A picture with no pixel grid, or frames
   that disagree on it, is refused `PIXEL_GRID_UNRELIABLE`: use `mode: "convert"` with `cells` (columns, default 64)
   to pixelate any picture instead. Scale the result up with `image.edit`'s nearest neighbour, never a smooth resize.

[`recipes.md`](recipes.md) has one call body and the check that proves it.

## Mistakes people make

- **`fit` with one side.** `fit` needs both `width` and `height`; one side alone keeps the aspect and the call is
  refused if you name `fit`.
- **`quality` on a lossless format.** It applies to `jpeg`, `webp` and `avif` only. A `png` call that names it is refused.
- **`zoom` with `width` or `height`.** Give `zoom` alone, or the size alone.
- **Tracing a photograph.** `svg.trace` is for flat shapes. Count the paths and look at the result before you use a trace of a photo. Start from `colormode: "binary"` for a one-colour mark.
- **A sheet past 4096 px a side.** Too many columns at a large `cell` is refused before the call runs; too many rows
  fails by name when it runs. Split the pictures over two sheets, or lower `cell`.
- **Smoothing pixel art.** `image.convert` resizes smoothly: a 1x sprite from `image.pixel_clean` goes up whole
  with nearest neighbour, or it blurs.
- **Alpha into JPEG.** JPEG has no transparency. For a cut-out that must keep it, use `png`, `webp` or `avif`.

## How to prove it

- **Size and format.** Send the output to `media.probe {files: [...]}`: width, height and codec come from ffprobe's
  JSON. `fit: "cover"` and `fill` give exactly `width` by `height`; `contain` gives a picture inside it.
- **Look.** Open the output. For a trace, put the source and `svg.render` of the trace side by side and compare
  edges, holes (the inside of an "o") and colour count. For a conversion, compare a crop at 100%.
- **Weight.** Read each output's `bytes` in the record. For a trace also count paths:
  `grep -o "<path" trace.svg | wc -l` in a bash `sandbox.run`. A mark that needs thousands of paths needs a higher
  `filter_speckle` or a binary colour mode, not a longer wait.
- **A measured difference.** In a `sandbox.run` python entry (Pillow and numpy are there), load the source and the
  re-rasterised trace at the same size and print the mean absolute difference per channel. No threshold is fixed
  in this engine: compare two settings with each other and keep the lower.

## What it cannot do

- `image.convert` writes only the six formats above: no HEIC, no RAW, no multi-page output, no colour-managed ICC
  conversion.
- `svg.render` makes PNG or PDF only. Resvg reads linked files from the call's own inputs, never from the network.
- `svg.trace` writes SVG only, with vtracer's own path model: no text objects, no gradients, no layers you can name.
- `image.sheet` takes the pictures as they are: no crop, no font of your own, a plain light ground. Transparent
  pictures sit on white.
- None of the three edits pixels in place (no crop box, no rotate, no colour grade): a pixel edit is a `sandbox.run`.

## Do not

- Do not send one call per image when `items` takes up to 64 in one call.
- Do not convert from an earlier conversion when the original is on hand. Convert once, from the original.
- Do not claim a trace "matches" before you have looked at the two side by side.

## Choosing and checking image components

Use `sharp` and its `sharp-libvips` dependency for a repeatable raster resize, or `imagemagick` for a command-line composite. Compare dimensions and alpha. For SVG, keep the original viewBox and references through `svgo`, then rasterize with `resvg-js` to catch missing symbols. Use `xprite-pixelate` on enlarged pixel art and inspect the recovered cell size at corners and center before accepting the palette.
