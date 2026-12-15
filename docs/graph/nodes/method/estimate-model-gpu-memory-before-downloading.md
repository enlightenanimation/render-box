# Estimate a model's GPU memory and fit before downloading

Method · `method:estimate-model-gpu-memory-before-downloading`

Compute weights, KV cache and runtime overhead from the hub metadata for the intended context and batch, and check fit on the target GPUs before pulling weights.

- Source: https://github.com/huggingface/skills/blob/8ab9f63527603e0422cbc81aa275a1c11dcffa64/skills/hf-mem/SKILL.md
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/huggingface/skills)
- Also called: gpu memory estimate, hf-mem, will it fit vram

## When to use

Deciding whether a model can run on a given GPU (for example a size and speed budget for a render machine).

## Decide

Use the per-GPU required figure, not total divided by GPUs; context length can dominate.

## Inputs

model id or file, GPU memory, context length, batch, KV dtype

## Method

Run the estimator with GPU memory; read total, offloaded and fit; compare quantizations for GGUF/ONNX; report warnings.

## Expected artifact

JSON with weights, kv_cache, overhead, fit

## Check

fits=true at the intended context and batch.

## Failure clue

Default maximum context making a small model look too big; offloaded weights needing system RAM.

## Provenance

https://github.com/huggingface/skills@8ab9f6352760 skills/hf-mem/SKILL.md

## Links

- part of [skills](../repo/huggingface--skills.md) (`repo:huggingface/skills`): method:estimate-model-gpu-memory-before-downloading provenance names 'huggingface skills'
