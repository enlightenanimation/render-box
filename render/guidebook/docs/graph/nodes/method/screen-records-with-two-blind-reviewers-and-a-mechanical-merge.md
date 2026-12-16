# Screen records with two blind reviewers and a mechanical merge

Method · `method:screen-records-with-two-blind-reviewers-and-a-mechanical-merge`

Freeze inclusion criteria and ordered exclusion codes write-once, give two reviewers seeded blind batches, merge mechanically, keep conflicts and missing answers open, and report agreement statistics.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/skills/omh-systematic-review/SKILL.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: blind review, dual screening, inter-rater agreement
- 'blind review' also names, in rank order: `method:iterate-until-verified`, `method:review-a-pixel-sprite-as-a-flat-1x-silhouette-with-blind-dual-review`, `verifier:blind-audiovisual-review-packet`

## When to use

Labelling or screening a corpus where two judges (agents or people) must be independent, e.g. curating training examples.

## Decide

A criteria change after freeze means a new directory, never an edited protocol; a missing answer is never an exclusion.

## Inputs

Deduplicated records, approved criteria and codes, integer seed.

## Method

Pilot on 25-50 records with a throwaway freeze; freeze for real; prepare blind A/B batches; collect answers; merge deterministically; list conflicts and pending ids; compute agreement.

## Expected artifact

Write-once protocol, manifests, merge with counts, agreement stats.

## Check

Reviewer independence recorded; merge reproducible from inputs.

## Failure clue

Reviewers seeing each other's answers; silent exclusions of unanswered items.

## Provenance

rlaope/oh-my-hermes skills/omh-systematic-review/SKILL.md

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:screen-records-with-two-blind-reviewers-and-a-mechanical-merge provenance names 'rlaope oh my hermes'
