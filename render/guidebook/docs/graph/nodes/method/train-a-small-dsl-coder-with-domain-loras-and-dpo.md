# Train a small DSL coder with domain LoRAs and DPO

Method · `method:train-a-small-dsl-coder-with-domain-loras-and-dpo`

Fine-tune a small code model to write a custom DSL: compact cacheable per-domain system prompts with rules and retrieved docs, per-domain LoRAs, a unified SFT adapter, then a DPO stage, served locally behind an OpenAI-compatible endpoint.

- Source: https://github.com/n1m21n/infinite/blob/9ab78341c572276e16e8495a0426a9a04eff372e/docs/research/field-coder/README.md
- First published 2026-08-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/n1m21n/Infinite)
- Also called: DSL code model, LoRA DPO, field coder, local coding model

## When to use

An engine has its own language that general models write badly.

## Decide

Split by domain (sound, visual, 3D, graph); keep prompts short and cacheable.

## Inputs

Validator-checked DSL examples per domain, a small base coder model, a GPU session.

## Method

Write per-domain rule prompts; build SFT data from validated programs; train rank-32 domain LoRAs and a unified adapter with 4-bit QLoRA; build preference pairs from passing versus failing programs and run DPO; serve locally and check outputs with the engine validator.

## Expected artifact

Adapters plus a local server and MCP tools.

## Check

Validator pass rate on held-out asks before and after each stage.

## Failure clue

Outputs with forbidden syntax the rules ban; gains only on training prompts.

## Provenance

n1m21n/infinite tools/field-coder/Field_Coder_Colab_Trainer.ipynb, tools/field-coder/prompts.py

## Links

- part of [Infinite](../repo/n1m21n--infinite.md) (`repo:n1m21n/infinite`): method:train-a-small-dsl-coder-with-domain-loras-and-dpo provenance names 'n1m21n infinite'
