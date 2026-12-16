# Slice a large model by range requests for tests

Method · `method:slice-a-large-model-by-range-requests-for-tests`

Make a tiny test copy of a huge hub model (few layers or experts) by downloading only the needed tensors with HTTP range requests, then test conversion and inference on it.

- Source: https://github.com/ggml-org/llama.cpp/blob/0a59041a37667478c8dd35f5b37ed264455372ef/skills/slice-model/SKILL.md
- First published 2023-03-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/ggml-org/llama.cpp)
- Also called: model slice, tiny model for CI

## When to use

A conversion or inference path must be tested on a model too large to download.

## Decide

Keep the real architecture and tensor names but cut layer/expert counts.

## Inputs

Hub repo, config, safetensors index.

## Method

Read config and index; choose layers/experts to keep; range-fetch only those tensors; rewrite config counts; adapt the reference script when tensor names differ; run conversion and a short generation.

## Expected artifact

A small model folder with the same architecture.

## Check

Conversion succeeds and generation runs; tensor shapes match the original per layer.

## Failure clue

Script heuristics missing new tensor names; config counts not updated.

## Provenance

ggml-org/llama.cpp skills/slice-model/SKILL.md

## Links

- part of [llama.cpp](../repo/ggml-org--llama.cpp.md) (`repo:ggml-org/llama.cpp`): method:slice-a-large-model-by-range-requests-for-tests provenance names 'ggml org llama cpp'
