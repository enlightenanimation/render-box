# Train a matte, depth and normal student on renderer-made data

Method · `method:train-a-matte-depth-normal-student-on-renderer-made-data`

Train one small CPU-fast network for matte, depth and normal from the engine own supersampled renders (composite, alpha, depth, normal) plus clean-licensed photos with pseudo-masks, replacing several third-party models.

- Source: https://github.com/n1m21n/infinite
- Also called: clean-room model, matte depth normal, render-trained student

## When to use

An app needs fast local matting, depth or restoration models with clean licences.

## Decide

Generate labels from your own renderer; use only permissively licensed data.

## Inputs

Renderer data generator, CC0 photo set, a small backbone.

## Method

Render 2x supersampled composite with alpha, depth and normal targets; add CC0 photos with pseudo-masks from a permissive segmenter; train a small backbone; export FP16 ONNX; check latency and memory on target CPU and compare with the models it replaces.

## Expected artifact

ONNX models with measured latency and quality.

## Check

Quality beats or matches the replaced model at the CPU latency budget.

## Failure clue

Licence-tainted training data; quality measured only on synthetic renders.

## Provenance

n1m21n/infinite tools/ml/colab/01_render_trained_matte_depth_normal.ipynb

## Links

- part of [Infinite](../repo/n1m21n--infinite.md) (`repo:n1m21n/infinite`)
- requires [onnxruntime](../tool/onnxruntime.md) (`tool:onnxruntime`)
- requires [torch](../tool/torch.md) (`tool:torch`)
- uses [onnx](../format/onnx.md) (`format:onnx`)
