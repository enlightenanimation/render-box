# Recursively aggregate sampled solutions

Method · `method:recursively-aggregate-sampled-solutions`

Test-time scaling: sample many full solutions, have the model merge random small subsets into improved solutions, and repeat for a few rounds.

- Source: https://arxiv.org/pdf/2509.26626#page=4
- Status: proposed
- First published 2025-09-30 (day; first version of the paper) · [source](https://arxiv.org/abs/2509.26626v1)
- Also called: RSA, self-aggregation, test-time scaling

## When to use

One-shot generation of a program, plan or answer is unreliable and more compute is available.

## Decide

Use aggregation of subsets rather than majority vote when solutions are long and partly right.

## Inputs

Task prompt; budget N samples, subset size K, rounds T.

## Method

Generate N solutions; form N random subsets of K; prompt the model to combine each subset into one better solution; repeat T rounds; pick the final by a check or vote.

## Expected artifact

Population of refined solutions and a chosen final.

## Check

Measured pass rate rises round over round on a scored task set.

## Failure clue

Population collapses to copies of one wrong answer: raise N or diversity.

## Provenance

saved reference (RSA description)
