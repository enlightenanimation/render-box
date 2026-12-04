---
name: render-box-image-convert-vector
description: Convert, resize and blur images with image.convert (libvips), rasterise or convert SVG with svg.render (resvg, librsvg), and trace a raster to vectors with svg.trace (vtracer) on Render Box. Load it before you change an image format or size, make a thumbnail ladder, turn an SVG into PNG or PDF, or vectorise flat artwork.
---

# Image conversion and vectors on Render Box

Read `render-box` first for the call flow. Three one-input ops cover most image plumbing. Each returns one file and takes `items` (up to 64 variants in one call, one machine each), so send a whole ladder as one call.
Frames are film, not slides: these ops move pixels and paths; they do not decide what is on a film frame.

## Pick the op

| Job | Op | Output |
| --- | --- | --- |
| Change format, size, quality, or blur a placeholder | `image.convert` | `out/image.<format>` |
| SVG to PNG at a size, or SVG to PDF | `svg.render` | `out/image.png` or `out/image.pdf` |
| Flat artwork (logo, icon, drawing) back to vectors | `svg.trace` | `out/trace.svg` |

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

[`recipes.md`](recipes.md) has one call body and the check that proves it.

## Mistakes people make

- **`fit` with one side.** `fit` needs both `width` and `height`; one side alone keeps the aspect and the call is
  refused if you name `fit`.
- **`quality` on a lossless format.** It applies to `jpeg`, `webp` and `avif` only. A `png` call that names it is refused.
- **`zoom` with `width` or `height`.** Give `zoom` alone, or the size alone.
- **Tracing a photograph.** `svg.trace` is for flat shapes. Count the paths and look at the result before you use a trace of a photo. Start from `colormode: "binary"` for a one-colour mark.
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
- None of the three edits pixels in place (no crop box, no rotate, no colour grade): a pixel edit is a `sandbox.run`.

## Do not

- Do not send one call per image when `items` takes up to 64 in one call.
- Do not convert from an earlier conversion when the original is on hand. Convert once, from the original.
- Do not claim a trace "matches" before you have looked at the two side by side.
