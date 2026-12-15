# Let a generation quality judge fail open with one retry

Method · `method:let-a-generation-quality-judge-fail-open-with-one-retry`

A model judge on generated assets may only improve results: deterministic checks first, the judge fails open when slow or broken, at most one automatic retry, the better result kept, and the user told.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/124-forge-hardening-24-quality-gate-and-retry.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: judge retry, quality gate fail open

## When to use

An expensive generator on scarce GPU has an automated quality judge.

## Decide

Never let the judge withhold a delivered result or double the GPU load.

## Inputs

Finished asset, deterministic checks, judge endpoint, retry budget.

## Method

Run free checks (parses, has geometry, sane bounds, triangle range, textures present); call the judge under a time bound; on judge error deliver; retry once only when not busy and not charged twice; keep the better of the two; never swap a model the user has seen; keep shadow judging bounded.

## Expected artifact

Delivered asset with a gate record (checks, judge verdict or skip, retry).

## Check

Tests per judge failure mode (down, slow, nonsense) prove delivery within the bound; a test proves one retry and one charge.

## Failure clue

Good models discarded or users charged twice during a judge outage.

## Provenance

repo:nirholas/three.ws prompts/archive/124-forge-hardening-24-quality-gate-and-retry.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:let-a-generation-quality-judge-fail-open-with-one-retry provenance names 'nirholas three ws'

## Linked from

- [Subordinate a VLM judge to deterministic hard gates](subordinate-a-vlm-judge-to-deterministic-hard-gates.md) (`method:subordinate-a-vlm-judge-to-deterministic-hard-gates`) alternative to this
