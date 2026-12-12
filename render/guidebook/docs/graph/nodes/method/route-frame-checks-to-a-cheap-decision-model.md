# Route frame checks to a cheap decision model

Method · `method:route-frame-checks-to-a-cheap-decision-model`

Let a cheap multimodal decision model screen every frame of a generated video and send only flagged frames to the expensive model for review; reported 90% lower review cost and 75% less time.

- Source: known only from saved posts, which the public graph never names; no public page was found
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

post:2112104872451756348 (SageCut with Sage by Levanto Labs, Remotion videos)

## Links

- uses [Sage (Levanto Labs)](../model/sage-levanto-labs.md) (`model:sage-levanto-labs`): model:sage-levanto-labs summary names 'sagecut'
