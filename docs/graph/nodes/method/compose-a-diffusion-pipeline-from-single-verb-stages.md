# Compose a diffusion pipeline from single-verb stages

Method · `method:compose-a-diffusion-pipeline-from-single-verb-stages`

Build each video diffusion pipeline as an ordered list of stage objects that each own one verb (validate, encode, schedule, denoise, decode), so adding a model means assembling existing stages plus a config, not writing a new monolith.

- Source: https://github.com/hao-ai-lab/FastVideo/blob/main/fastvideo/pipelines/AGENTS.md
- Also called: modular diffusion pipeline, pipeline stages

## When to use

Adding or porting a video model into an inference runtime.

## Decide

Reuse stages; write a new stage only for a verb no stage covers.

## Inputs

Model architecture config, pipeline config, sampling presets.

## Method

Define arch and pipeline configs; assemble stages in order; keep sampling defaults in presets; test each stage against reference tensors.

## Expected artifact

A registered pipeline built from stages.

## Check

Stage-level tensor parity with the reference implementation.

## Failure clue

Model-specific logic leaks into a shared stage and breaks other models.

## Provenance

https://github.com/hao-ai-lab/FastVideo/blob/main/fastvideo/pipelines/AGENTS.md

## Links

- alternative to [Diffusers](../tool/diffusers.md) (`tool:diffusers`): stage objects in one runtime rather than per-model pipeline classes
- part of [FastVideo](../repo/hao-ai-lab--fastvideo.md) (`repo:hao-ai-lab/fastvideo`)
