# Match reference preprocessing before comparing model quality

Method · `method:match-reference-preprocessing-before-comparing-model-quality`

Check LFM2 image preprocessing against the reference implementation. Compare image size, resize, grid, tiles, width and height before attributing a difference to the model.

- Source: https://github.com/ggml-org/llama.cpp/blob/4a45de4f2c68f3d144f6c2431ad7c1da7e53c99e/tests/test-mtmd-impl.cpp
- First published 2023-03-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/ggml-org/llama.cpp)
- Also called: preprocessing parity, tiling rounding mismatch

## When to use

A model run through a second runtime (llama.cpp, ONNX, a port) scores or looks worse than the reference.

## Decide

Treat preprocessing as the first suspect before blaming weights or quantisation.

## Inputs

The same images; the reference preprocessing code; the port's preprocessing.

## Method

Dump the tensors both stacks feed the model for a sweep of image sizes; compare tile layout and rounding; fix the port until they agree, then rerun the quality comparison.

## Expected artifact

A table of image sizes where the two preprocessors disagree, ending empty.

## Check

Bit-equal or tolerance-equal input tensors across the swept sizes before any quality score is compared.

## Failure clue

Quality loss that appears only at certain aspect ratios or sizes.

## Provenance

saved reference; llama.cpp b11774 LFM2 tiling fix
