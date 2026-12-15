# Refine short video prompts into structured captions

Method · `method:refine-short-video-prompts-into-structured-captions`

Expand a user's short prompt into the dense caption style the video model was trained on (subject, action, scene, optional camera, light and mood) with a small LoRA-tuned language model before sampling.

- Source: https://github.com/pku-yuangroup/open-sora-plan/blob/0491d5789c81105451710bbb2eae6ea63c4fe63c/docs/Prompt_Refiner.md
- First published 2024-02-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/PKU-YuanGroup/Open-Sora-Plan)
- Also called: caption upsampling, prompt expansion, prompt refiner
- 'caption upsampling' also names, in rank order: `method:rewrite-short-prompts-with-an-llm-before-generation`
- 'prompt expansion' also names, in rank order: `method:expand-a-terse-generation-prompt-into-a-five-component-prompt`, `model:lightx2v/minimax-h3-prompt-rewriter-qwen3.8-27b-ref2va`

## When to use

Users type short prompts but the video model was trained on long captions, so short prompts underperform.

## Decide

Fine-tune a small LLM on short-to-long caption pairs rather than prompting a general model ad hoc.

## Inputs

Pairs of short prompts and long training-style captions (about 32k), a base LLM.

## Method

Instruct: rewrite to include subject description, action and scene, optionally camera language, light and atmosphere, add plausible motion, keep it fluent. Train a LoRA, merge, and run the refiner on every prompt before the video sampler.

## Expected artifact

A refined caption passed to the sampler.

## Check

Compare clips from raw and refined prompts with the same seed (CLIP score, human pick).

## Failure clue

Refined prompts invent content: training pairs added objects not implied by the short prompt.

## Provenance

https://github.com/pku-yuangroup/open-sora-plan/blob/main/docs/Prompt_Refiner.md

## Links

- part of [open-sora-plan](../repo/pku-yuangroup--open-sora-plan.md) (`repo:pku-yuangroup/open-sora-plan`): method:refine-short-video-prompts-into-structured-captions provenance names 'pku yuangroup open sora plan'
