# Align denoiser guide buffers with the color pass

Method · `method:align-denoiser-guide-buffers-with-the-color-pass`

Keep the denoiser’s evidence about edges registered to the image it cleans.

- Source: docs/methods-color-image.md#align-denoiser-guide-buffers-with-the-color-pass
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-color-image.md#align-denoiser-guide-buffers-with-the-color-pass)

## Decide

Render color, albedo and normal guides with the same camera, pixel grid and sample policy. Identify any preprocessing independently.

## Expected artifact

Read matched edge probes in the guides and compare boundary error against a clean reference. Keep all inputs editable and claim only the alignment check if the actual denoiser is unavailable.

## Check

Make two thin adjacent objects with distinct guide values. Run a correctly aligned guide pair and a control shifted one pixel horizontally while keeping the beauty frame unchanged.

## Failure clue

Run a correctly aligned guide pair and a control shifted one pixel horizontally while keeping the beauty frame unchanged. Read matched edge probes in the guides and compare boundary error against a clean reference.

## Provenance

[RenderKit/oidn at pinned source](https://github.com/RenderKit/oidn/blob/6602ee2ca38a1a2a02135beed8f6e68eed630180/doc/api.md) · [Terms](https://github.com/RenderKit/oidn/blob/6602ee2ca38a1a2a02135beed8f6e68eed630180/LICENSE.txt) (Apache-2.0).
