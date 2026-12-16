# Test score-distillation guidance on a 2D image first

Method · `method:test-score-distillation-guidance-on-a-2d-image-first`

Before a text-to-3D or material run, optimise a plain 2D image with the same SDS guidance and schedule to see whether the guidance settings converge.

- Source: https://github.com/zzzyuqing/dreammat/blob/92afaa64d5fc53002701995d1f9beef8f7ba3d12/threestudio_dreammat/2dplayground.ipynb
- First published 2024-05-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/zzzyuqing/DreamMat)
- Also called: guidance debugging, score distillation test, sds 2d playground

## When to use

Tuning a diffusion guidance (SDS, VSD) for a 3D or texture optimisation is slow to iterate.

## Decide

Debug guidance on a 2D latent; move to 3D only when the 2D result is clean.

## Inputs

Guidance model, prompt, learning-rate schedule.

## Method

1) Make a learnable 2D latent or image. 2) Apply the guidance loss with the planned schedule. 3) Watch intermediate images. 4) Transfer the settings to the 3D config.

## Expected artifact

A 2D image per setting plus chosen guidance config.

## Check

2D result matches prompt without saturation or noise.

## Failure clue

Over-saturated or noisy 2D image signals guidance scale or schedule errors that would ruin the 3D run.

## Provenance

https://github.com/zzzyuqing/DreamMat/blob/92afaa64d5fc53002701995d1f9beef8f7ba3d12/threestudio_dreammat/2dplayground.ipynb

## Links

- part of [dreammat](../repo/zzzyuqing--dreammat.md) (`repo:zzzyuqing/dreammat`): method:test-score-distillation-guidance-on-a-2d-image-first provenance names 'zzzyuqing dreammat'
