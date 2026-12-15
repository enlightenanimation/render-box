# Prune video transformer blocks by measured influence

Method · `method:prune-video-transformer-blocks-by-measured-influence`

Shrink a large video-and-audio diffusion transformer by measuring each block influence on video and audio tokens, removing the least influential blocks, then optionally recovering with short training or distillation.

- Source: https://github.com/fuyi25/minimax-h3-tiny/blob/408d92a0e86117400ad734514d603d96b286e1e6/README.md
- First published 2026-11-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/fuyi25/MiniMax-H3-Tiny)
- Also called: h3 tiny, structured pruning dit
- 'h3 tiny' also names, in rank order: `repo:fuyi25/minimax-h3-tiny`

## When to use

A video model is too large for available GPUs.

## Decide

Remove whole blocks ranked by measured influence rather than uniform layer dropping.

## Inputs

Model weights, calibration prompts.

## Method

Measure per-block influence on outputs for each token type; remove low-influence blocks to the target size; sample without training to check; recover with fine-tuning or few-step distillation; quantize for deployment.

## Expected artifact

Pruned checkpoints at several sizes.

## Check

Compare samples and audio sync on fixed prompts against the full model.

## Failure clue

Audio desync or motion collapse when audio-critical blocks were removed.

## Provenance

repo:fuyi25/minimax-h3-tiny README.md

## Links

- part of [H3-Tiny](../repo/fuyi25--minimax-h3-tiny.md) (`repo:fuyi25/minimax-h3-tiny`): method:prune-video-transformer-blocks-by-measured-influence provenance names 'fuyi25 minimax h3 tiny'
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): method:prune-video-transformer-blocks-by-measured-influence provenance names 'minimax h3'
