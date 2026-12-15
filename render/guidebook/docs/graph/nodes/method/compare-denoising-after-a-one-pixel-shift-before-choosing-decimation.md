# Compare denoising after a one-pixel shift before choosing decimation

Method · `method:compare-denoising-after-a-one-pixel-shift-before-choosing-decimation`

Downsampling during decomposition can change coefficient selection when a small detail moves by one pixel.

- Source: docs/methods-color-image.md#compare-denoising-after-a-one-pixel-shift-before-choosing-decimation
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-color-image.md#compare-denoising-after-a-one-pixel-shift-before-choosing-decimation)

## Decide

Check a shifted input and align the reconstructed outputs before judging stability. Consider an undecimated representation when consistency matters.

## Expected artifact

The intended route keeps target detail and gives similar aligned outputs. A shift-sensitive route shows a position-dependent difference.

## Check

Denoise a stripe plus noise at two neighboring positions. Shift one result back and measure the stripe and edge amplitudes.

## Failure clue

Shift one result back and measure the stripe and edge amplitudes. A shift-sensitive route shows a position-dependent difference.

## Provenance

[Pinned upstream reference](https://github.com/PyWavelets/pywt/blob/c3cd0a001c33e345219626b46c43d19e7acc0c22/doc/source/ref/swt-stationary-wavelet-transform.rst#L8) · [Upstream terms](https://github.com/PyWavelets/pywt/blob/c3cd0a001c33e345219626b46c43d19e7acc0c22/LICENSE) (project license with MIT grant and separately noted bundled components).
