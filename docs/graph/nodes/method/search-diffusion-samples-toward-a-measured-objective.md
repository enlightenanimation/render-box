# Search diffusion samples toward a measured objective

Method · `method:search-diffusion-samples-toward-a-measured-objective`

Treat the denoising chain as a tree and spend extra compute on tree search guided by a measured objective, instead of rerolling whole samples and voting.

- Status: proposed
- Also called: DTS, MCTS diffusion, inference-time alignment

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

repo:vineetjain96/diffusion-tree-sampling; post:1940048188708167726

## Links

- part of [Diffusion Tree Sampling](../repo/vineetjain96--diffusion-tree-sampling.md) (`repo:vineetjain96/diffusion-tree-sampling`)
