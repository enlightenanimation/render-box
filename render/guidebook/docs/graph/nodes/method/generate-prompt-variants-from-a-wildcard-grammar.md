# Generate prompt variants from a wildcard grammar

Method · `method:generate-prompt-variants-from-a-wildcard-grammar`

Expand a template with alternatives and wildcards (combinatorially or at random) to produce many prompt variants for batch generation.

- Source: https://github.com/invoke-ai/invokeai/blob/254193564d7f51809c57b3a46e512a1a39f08d07/invokeai/app/util/dynamicprompts.py
- First published 2022-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/invoke-ai/InvokeAI)
- Also called: combinatorial prompts, dynamic prompts, prompt grammar, wildcards

## When to use

A batch needs systematic variation across subjects, styles or attributes.

## Decide

Use combinatorial expansion for exhaustive grids and random sampling with a seed for large spaces.

## Inputs

Template with {a|b} alternatives and named wildcard files.

## Method

Parse the template, list referenced wildcards, expand by the chosen generator with a cap on count, keep the seed for reproducibility.

## Expected artifact

A list of concrete prompts with their seed.

## Check

Count matches the expected product of alternatives; parse errors reported before generation.

## Failure clue

Unbounded combinatorial explosion; missing wildcard files silently skipped.

## Provenance

invoke-ai/invokeai app/util/dynamicprompts.py; community grammar-prompt nodes

## Links

- part of [invokeai](../repo/invoke-ai--invokeai.md) (`repo:invoke-ai/invokeai`): method:generate-prompt-variants-from-a-wildcard-grammar provenance names 'invoke ai invokeai'
