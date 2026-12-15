# Route frame checks to a cheap decision model

Method · `method:route-frame-checks-to-a-cheap-decision-model`

SageCut uses Sage to check video frames against binary questions, then sends selected frames for further review.

- Source: https://github.com/levantolabs/sagecut-release/blob/549f745959d29e0452b238ac23d98b1cc2cdcfb3/README.md
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/levantolabs/sagecut-release)
- Also called: SageCut, cheap screener, frame QA triage

## When to use

A gate must review thousands of frames and frontier-model review is too slow or costly.

## Decide

Two tiers: a cheap model passes or flags each frame; the frontier model reviews only flags before votes.

## Inputs

Rendered frames or sampled frames, the check list, a cheap multimodal classifier, a frontier reviewer.

## Method

Sample frames; ask the cheap model one yes/no question per check; collect flags with reasons; send flagged frames plus neighbours to the frontier model; record both verdicts.

## Expected artifact

A review report listing flagged frames, both verdicts and total cost.

## Check

Seed known-bad frames and confirm the screener flags them (recall); compare cost and time to full frontier review on the same clip.

## Failure clue

Screener misses seeded defects; nearly every frame flagged; frontier reviewer disagrees with most flags.

## Provenance

saved reference (SageCut with Sage by Levanto Labs, Remotion videos)

## Links

- uses [Sage (Levanto Labs)](../model/sage-levanto-labs.md) (`model:sage-levanto-labs`): model:sage-levanto-labs summary names 'sagecut'
