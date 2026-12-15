# Fine-tune a model from one YAML config and inspect its label masks

Method · `method:fine-tune-a-model-from-one-yaml-config-and-inspect-label-masks`

Describe a whole fine-tuning run (base model, adapter, datasets, method, parallelism) in one YAML file, preprocess it with a debug view of tokenised samples and masked labels, then train, merge and export.

- Source: https://github.com/axolotl-ai-cloud/axolotl/blob/c75dcca3f99d47167eecd3dcb315c0b46d36b3c4/AGENTS.md
- First published 2023-04-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/axolotl-ai-cloud/axolotl)
- Also called: GRPO, LoRA, QLoRA, SFT config, axolotl, fine-tune on traces
- 'axolotl' also names, in rank order: `repo:axolotl-ai-cloud/axolotl`
- 'grpo' also names, in rank order: `method:train-a-small-model-on-a-constrained-planning-task-with-grpo-rule-rewards`

## When to use

Harness traces, judge decisions or format examples are to become a small task model (text, vision or audio) by SFT, preference tuning or RL with verifiable rewards.

## Decide

Pick the method by data shape: SFT for input-output pairs, DPO/IPO for chosen-rejected pairs, KTO for unpaired labels, ORPO without a reference model, GRPO when a program can score outputs; pick LoRA/QLoRA unless the budget allows full fine-tuning.

## Inputs

Base model id; dataset files in a chat or instruction template; method and adapter choice; GPU count and memory.

## Method

Start from the closest example config for the model family and modality. Set datasets with their prompt template, the adapter and the training method key. Run the preprocess step with debug output and read several tokenised samples: only the assistant turns should carry labels and prompt tokens should be masked. Train; merge the adapter into the base; export to the serving format (GGUF or merged weights); keep the config beside the checkpoint so the run is reproducible.

## Expected artifact

A trained adapter or merged model, its exact YAML config, and the preprocessed dataset cache.

## Check

Preprocess debug shows masks on prompt tokens; a held-out set scored by the same verifier that cleaned the data improves over the base model.

## Failure clue

Labels on system or user tokens (model learns to echo prompts); chat template mismatch between training and serving; reward function that a degenerate output can satisfy.

## Provenance

axolotl-ai-cloud/axolotl AGENTS.md, docs/agents/*.md, src/axolotl/prompters.py, examples/* @c75dcca3

## Links

- part of [Axolotl](../repo/axolotl-ai-cloud--axolotl.md) (`repo:axolotl-ai-cloud/axolotl`): method:fine-tune-a-model-from-one-yaml-config-and-inspect-label-masks provenance names 'axolotl ai cloud axolotl'
