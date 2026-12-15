# Evolutionary prompt search with an inferred output style

Method · `method:evolutionary-prompt-search-with-an-inferred-output-style`

Infer the desired output style from a few dataset examples, then evolve a population of prompts by mutation and crossover guided by that style, scoring each generation.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/prompts.py
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: evolutionary prompt optimizer, genetic prompt search

## When to use

Prompt quality depends on output format/length and the space of wordings is wide.

## Decide

Use population search when no single failure mode dominates.

## Inputs

Seed prompt, examples, metric, population size and generations.

## Method

Ask a model to describe output length, tone, structure and content from examples; seed a population; mutate and cross over prompts conditioned on the style note; score, select, repeat.

## Expected artifact

Best prompt per generation with scores.

## Check

Score curve over generations; final prompt beats seed on held-out items.

## Failure clue

Population collapses to near-identical prompts; style note contradicts examples.

## Provenance

comet-ml/opik @a9184e21 sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/prompts.py

## Links

- alternative to [Hierarchical reflective prompt optimization](hierarchical-reflective-prompt-optimization.md) (`method:hierarchical-reflective-prompt-optimization`): population search over many variants instead of targeted failure repair
- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:evolutionary-prompt-search-with-an-inferred-output-style provenance names 'comet ml opik'
