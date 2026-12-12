# Score with the judge's probability-weighted expectation, not its top token

Method · `method:weight-judge-scores-by-their-logprobs`

Ask the judge model for a single score token, read the logprobs of every score value, and use the probability-weighted mean as the score.

- Source: no primary locator meeting the rule for this node type has been verified
- Also called: g-eval weighting, llm-as-a-verifier, logprob scoring

## When to use

A model judge rates outputs on a fine scale (say 1 to 8) and returns many ties or unstable scores.

## Decide

Use the expected score over the judge's score-token distribution instead of the argmax token.

## Inputs

Judge prompt, candidate output, an API exposing top logprobs for the score position.

## Method

Constrain the reply to one score token; request top-k logprobs; renormalise over valid score tokens; compute the weighted mean; optionally average over repeated prompts or criteria.

## Expected artifact

A continuous score per candidate with fewer ties.

## Check

Compare rank agreement with human labels and test-retest variance against argmax scoring on the same set.

## Failure clue

Score tokens split across tokenisations, or the API returns too few logprobs, so mass goes missing.

## Provenance

saved reference (LLM-as-a-Verifier)
