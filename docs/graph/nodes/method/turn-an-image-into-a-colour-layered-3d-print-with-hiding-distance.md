# Turn an image into a colour-layered 3D print using filament hiding distance

Method · `method:turn-an-image-into-a-colour-layered-3d-print-with-hiding-distance`

Reduce an image to a small palette, order colours as stacked physical layers, set per-colour heights using each filament's hiding distance with a Beer-Lambert style light model, preview in 3D and export STL or 3MF with swap instructions.

- Source: https://github.com/vycdev/Kromacut/blob/19c70aab537bd2eb695d8afef3875a26084a1eed/AGENTS.md
- First published 2025-09-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/vycdev/Kromacut)
- Also called: filament layers, hueforge style print, kromacut, lithophane
- 'kromacut' also names, in rank order: `repo:vycdev/kromacut`

## When to use

Making a multicolour relief print from a picture on a single-nozzle printer.

## Decide

Palette size by filament swaps you accept; layer heights from hiding distance, not guesswork.

## Inputs

Image, filament profiles with hiding distances.

## Method

Quantise colours; sort light to dark; simulate light through thin layers to choose heights (auto-paint); build the stacked mesh; preview; export STL/3MF and the layer change list.

## Expected artifact

STL or 3MF plus swap heights.

## Check

Simulated appearance matches the image within the benchmark score.

## Failure clue

Ignoring hiding distance gives muddy or washed-out colours.

## Provenance

https://github.com/vycdev/Kromacut/blob/19c70aab537bd2eb695d8afef3875a26084a1eed/AGENTS.md; https://github.com/vycdev/Kromacut/blob/19c70aab537bd2eb695d8afef3875a26084a1eed/src/docs/

## Links

- part of [Kromacut](../repo/vycdev--kromacut.md) (`repo:vycdev/kromacut`): method:turn-an-image-into-a-colour-layered-3d-print-with-hiding-distance provenance names 'vycdev kromacut'
- uses [3MF](../format/3mf.md) (`format:3mf`): method:turn-an-image-into-a-colour-layered-3d-print-with-hiding-distance summary names '3mf'
- uses [STL](../format/stl.md) (`format:stl`): method:turn-an-image-into-a-colour-layered-3d-print-with-hiding-distance summary names 'stl'

## Linked from

- [Auto-paint appearance benchmark with goldens](../verifier/auto-paint-appearance-benchmark-with-goldens.md) (`verifier:auto-paint-appearance-benchmark-with-goldens`) verifies this
