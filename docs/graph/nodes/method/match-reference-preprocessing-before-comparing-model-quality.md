# Match reference preprocessing before comparing model quality

Method · `method:match-reference-preprocessing-before-comparing-model-quality`

Before judging a ported model as worse, check that image tiling, resizing and rounding match the reference implementation exactly.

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

post:2112786645326172316; llama.cpp b11774 LFM2 tiling fix

## Linked from

- [Check a score gap is comparable and beyond noise before explaining it](check-a-score-gap-is-comparable-and-beyond-noise-before-explaining-it.md) (`method:check-a-score-gap-is-comparable-and-beyond-noise-before-explaining-it`) alternative to this
- [Validate a distilled or ported generator against its reference at widening scope](validate-a-distilled-generator-against-its-reference-at-widening-scope.md) (`method:validate-a-distilled-generator-against-its-reference-at-widening-scope`) alternative to this
