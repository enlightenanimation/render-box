# Score with the judge's probability-weighted expectation, not its top token

Method · `method:weight-judge-scores-by-their-logprobs`

LLM-as-a-Verifier computes a continuous score from the probabilities of allowed score tokens and can average across criteria and repeated checks.

- Source: https://arxiv.org/html/2607.05391v1
- First published 2026-07-06 (day; first version of the paper) · [source](https://arxiv.org/abs/2607.05391v1)
- Also called: g-eval weighting, llm-as-a-verifier, logprob scoring

## When to use

A model judge rates outputs on a fine scale (say 1 to 8) and returns many ties or unstable scores.

## Decide

Use the expected score over the judge's score-token distribution instead of the argmax token.

## Inputs

A judge prompt, candidate output and access to the scoring-token probabilities.

## Method

Map each valid score token to a value. Check that every required token is represented. Compute the probability-weighted mean over the scoring vocabulary and record any missing support before averaging across criteria.

## Expected artifact

A continuous score with a record of the scoring vocabulary and probability coverage.

## Check

Compare rank agreement with human labels and test-retest variance against argmax scoring on the same set.

## Failure clue

Score tokens split across tokenisations, or the API returns too few logprobs, so mass goes missing.

## Provenance

Kwok et al., LLM-as-a-Verifier, equation 3.1. Incomplete score-token coverage requires separate review.
