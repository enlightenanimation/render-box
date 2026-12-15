# Hierarchical reflective prompt optimization

Method · `method:hierarchical-reflective-prompt-optimization`

Improve a prompt by analysing failed eval items in batches, merging failure modes across batches, then rewriting the prompt once per top failure mode and keeping only rewrites that score better.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/sdks/opik_optimizer/src/opik_optimizer/algorithms/hierarchical_reflective_optimizer/prompts.py
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: HRPO, failure-mode prompt repair, reflective prompt optimizer

## When to use

A prompt has a scored eval set and fails in several distinct ways.

## Decide

Fix the most frequent evidenced failure modes one at a time rather than asking for a better prompt in general.

## Inputs

Prompt(s), dataset, metric with per-item reasons, an analysis model.

## Method

Score the prompt; split results into batches; per batch ask the model to list, group and rank failures using only the shown results; synthesise batch analyses into merged root causes; for each top cause ask for an in-place clarification or targeted added instruction; re-score each candidate and keep improvements.

## Expected artifact

An improved prompt plus a ranked list of failure modes with root causes.

## Check

Held-out score rises; each kept rewrite maps to a named failure mode.

## Failure clue

Analyses citing failures absent from the results; rewrites that bloat the prompt without score change.

## Provenance

comet-ml/opik @a9184e21 sdks/opik_optimizer/src/opik_optimizer/algorithms/hierarchical_reflective_optimizer/prompts.py; scripts/arc_agi/prompts/hrpo_*.md

## Links

- alternative to [Optimize an agent system prompt against an eval set](optimize-an-agent-system-prompt-against-an-eval-set.md) (`method:optimize-an-agent-system-prompt-against-an-eval-set`): targets named failure modes from batch root-cause analysis instead of free meta-prompt rewriting
- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:hierarchical-reflective-prompt-optimization provenance names 'comet ml opik'

## Linked from

- [Evolutionary prompt search with an inferred output style](evolutionary-prompt-search-with-an-inferred-output-style.md) (`method:evolutionary-prompt-search-with-an-inferred-output-style`) alternative to this
