# Add annealed coordinate noise when fitting a neural field

Method · `method:add-annealed-coordinate-noise-when-fitting-a-neural-field`

When fitting a neural field or grid representation, jitter the query coordinates with Gaussian noise whose scale anneals to zero; this acts like blurring the field and eases optimisation.

- Source: https://arxiv.org/pdf/2505.20473#page=4
- Status: proposed
- First published 2025-05-26 (day; first version of the paper) · [source](https://arxiv.org/abs/2505.20473v1)
- Also called: neural field fitting, stochastic preconditioning

## When to use

An SDF, radiance field or hash-grid fit gets stuck in poor local minima or noisy surfaces.

## Decide

Use coordinate noise instead of extra regularisers or coarse-to-fine schedules.

## Inputs

Training samples; an initial noise scale and schedule.

## Method

At each step add noise to input coordinates scaled by sigma; decay sigma to zero over training; keep everything else unchanged.

## Expected artifact

Fitted field with cleaner geometry.

## Check

Compare final loss and surface quality against the same fit without noise.

## Failure clue

Over-smooth result: sigma decayed too late.

## Provenance

paper:stochastic-preconditioning-for-neural-field-optimization (SIGGRAPH 2025); saved reference

## Links

- part of [Stochastic Preconditioning for Neural Field Optimization](../paper/stochastic-preconditioning-for-neural-field-optimization.md) (`paper:stochastic-preconditioning-for-neural-field-optimization`): method:add-annealed-coordinate-noise-when-fitting-a-neural-field provenance names 'stochastic preconditioning for neural field optimization'
