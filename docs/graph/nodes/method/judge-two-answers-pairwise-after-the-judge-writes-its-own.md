# Judge two answers pairwise after the judge writes its own

Method · `method:judge-two-answers-pairwise-after-the-judge-writes-its-own`

Ask a judge to first write its own answer, then compare answers A and B against it for correctness, helpfulness, relevance and concision, and emit one of five bracketed verdicts from much better to much worse.

- Source: https://github.com/open-compass/opencompass/blob/1c373835e256ad7e8ae88018ec44de166eb55569/opencompass/configs/datasets/subjective/arena_hard/arena_hard_compare_rawprompt.py
- First published 2023-06-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/open-compass/opencompass)
- Also called: A>>B verdict, Arena-Hard judge, pairwise LLM judge

## When to use

Open-ended outputs with no single reference need a relative ranking between two systems or two versions.

## Decide

Pairwise comparison against a baseline instead of absolute scores; five-level verdict so ties and margins are kept.

## Inputs

The user prompt, two candidate answers, a strong judge model.

## Method

Give the judge an impartial-judge system prompt: generate its own answer first, then find mistakes in each candidate, then weigh helpfulness, relevance, concision, creativity and missing information, then output exactly one label among A much better, A slightly better, tie, B slightly better, B much better. Run each pair in both orders to cancel position bias and aggregate into win rates.

## Expected artifact

Pairwise verdict labels and a win-rate table against the baseline.

## Check

Swap-order agreement rate; a sample of verdicts read by a person.

## Failure clue

Verdict flips when order swaps (position bias); longer answers always win (length bias).

## Provenance

open-compass/opencompass configs/datasets/subjective/arena_hard/arena_hard_compare_rawprompt.py

## Links

- part of [OpenCompass](../repo/open-compass--opencompass.md) (`repo:open-compass/opencompass`): method:judge-two-answers-pairwise-after-the-judge-writes-its-own provenance names 'open compass opencompass'

## Linked from

- [Single-answer rubric score judge](../verifier/single-answer-rubric-score-judge.md) (`verifier:single-answer-rubric-score-judge`) alternative to this
