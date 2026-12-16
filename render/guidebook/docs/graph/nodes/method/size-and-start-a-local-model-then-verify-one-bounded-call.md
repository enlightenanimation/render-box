# Size and start a local model then verify one bounded call

Method · `method:size-and-start-a-local-model-then-verify-one-bounded-call`

Pick a model and engine that fit a machine's memory, start it with the longest context the machine allows from the engine's official recipe, state the memory cost, and prove it answers with one bounded request.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/autonomous-grid/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: local llm serving, mlx-lm, ollama

## When to use

A model must run on a given machine (Mac or Linux GPU).

## Decide

Choose engine by hardware (MLX on Apple silicon, vLLM/SGLang on CUDA/ROCm); configure from the model's recipe page, else its own files.

## Inputs

Machine memory and GPU, model files, engine.

## Method

List models on disk; size weights plus KV cache for the target context; pick quantisation; start the server; send one short bounded chat; record latency and memory.

## Expected artifact

A running endpoint and a measured answer.

## Check

One bounded call returns; memory stays below the limit.

## Failure clue

Out-of-memory at long context, flags from an outdated guide.

## Provenance

github.com/autonomous-ai/openharness store/agents/autonomous-grid

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:size-and-start-a-local-model-then-verify-one-bounded-call provenance names 'autonomous ai openharness'
