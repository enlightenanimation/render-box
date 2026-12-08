# Freeze a rubric, then bulk-classify with a judge

Method · `method:freeze-a-rubric-then-bulk-classify-with-a-judge`

For large classification jobs, write and freeze the rubric before looking at the data, let a batch judge label every item, and read only what it flags, instead of hand-scanning or delegating scans to subagents.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/jevify-notice.md
- Also called: bulk classification, judge batch, rubric first

## When to use

Hundreds of items (files, messages, frames) need the same yes/no or category decision.

## Decide

Rubric first, data second; the judge does the bulk; the agent reads only flagged items.

## Inputs

The item list, a typed question set with criteria and examples.

## Method

Write the judge questions as typed criteria with labelled examples; freeze them; run a batch judge over all items; review flagged items and a small random sample of unflagged ones; adjust the rubric only by starting a new run.

## Expected artifact

A labelled item list and a short flagged subset for human or agent review.

## Check

Spot-check a random sample of unflagged items for misses.

## Failure clue

Rubric tuned after seeing the data, so the batch only confirms what the agent expected.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/jevify-notice.md ; packages/coding-agent/src/prompts/tools/eval-judge.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`)
- uses [Vision-language model judge](../verifier/vlm-judge.md) (`verifier:vlm-judge`)

## Linked from

- [Score against an anchored rubric and improve to a target](score-against-an-anchored-rubric-and-improve-to-a-target.md) (`method:score-against-an-anchored-rubric-and-improve-to-a-target`) alternative to this
