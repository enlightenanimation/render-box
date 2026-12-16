# Search diffusion samples toward a measured objective

Method · `method:search-diffusion-samples-toward-a-measured-objective`

Treat the denoising chain as a tree and spend extra compute on tree search guided by a measured objective, instead of rerolling whole samples and voting.

- Source: https://github.com/vineetjain96/diffusion-tree-sampling/blob/2786543e35300cd5391c747def7c155ac084b8f7/src/core/sampling/mcts_parallel.py
- Status: proposed
- First published 2025-06-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/vineetjain96/Diffusion-Tree-Sampling)
- Also called: DTS, MCTS diffusion, inference-time alignment
- 'dts' also names, in rank order: `repo:vineetjain96/diffusion-tree-sampling`

## When to use

A generated image must satisfy a numeric check the model was not trained on.

## Decide

Use tree search over partial denoising states when rerolls rarely pass.

## Inputs

Diffusion model; scoring function on final samples.

## Method

Expand partial denoising states as tree nodes; roll out to completion and score; back up scores; expand promising branches until budget ends; return the best.

## Expected artifact

Samples that score higher on the objective as compute grows.

## Check

Objective score increases with budget versus best-of-N at equal compute.

## Failure clue

Score rises but images degrade: the objective is being hacked; add a quality term.

## Provenance

repo:vineetjain96/diffusion-tree-sampling; saved reference

## Links

- part of [Diffusion Tree Sampling](../repo/vineetjain96--diffusion-tree-sampling.md) (`repo:vineetjain96/diffusion-tree-sampling`): method:search-diffusion-samples-toward-a-measured-objective provenance names 'vineetjain96 diffusion tree sampling'
