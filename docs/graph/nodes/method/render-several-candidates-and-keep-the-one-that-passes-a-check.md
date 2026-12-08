# Render several candidates and keep the one that passes a check

Method · `method:render-several-candidates-and-keep-the-one-that-passes-a-check`

For a generated page or image, render a few variants and keep the one that scores best on a stated measurable check such as clean lettering.

- Status: proposed
- Also called: best of N, candidate selection

## When to use

Generation is cheap but one sample often has a visible defect.

## Decide

Keep N small (about three) and pick by a declared check, not by taste.

## Inputs

Prompt or layout; check function.

## Method

Render N variants; score each with the check (OCR match for speech bubbles, artefact detector); keep the best; log scores.

## Expected artifact

Chosen render plus per-candidate scores.

## Check

Chosen candidate passes the check; logged scores show why.

## Failure clue

All candidates fail the same check: fix the input, not the sampling.

## Provenance

repo:7err4/fumika (renders three, keeps cleanest); post:2119301388857745593

## Links

- uses [measure.text_match](../op/measure.text_match.md) (`op:measure.text_match`)

## Linked from

- [Recursively aggregate sampled solutions](recursively-aggregate-sampled-solutions.md) (`method:recursively-aggregate-sampled-solutions`) alternative to this
