# Probe a VLM judge with meaning-preserving shifts

Method · `method:probe-a-vlm-judge-with-meaning-preserving-shifts`

Before trusting a vision-language model as a gate, re-ask it on the same frame shifted by a pixel or re-encoded; unstable answers mean the vote is noise.

- Also called: model vote robustness, one pixel shift, vlm judge stability

## When to use

A gate or measure uses a VLM answer about a rendered frame.

## Decide

Accept the VLM verdict only if it holds across small meaning-preserving perturbations; otherwise fall back to a pixel measure or a human look.

## Inputs

The frame; the question; three to five perturbed copies (1 px shifts, a crop margin, a re-encode).

## Method

Ask the same question on each copy with the same prompt and seed; count agreement; record it with the verdict.

## Expected artifact

Verdict plus agreement ratio across perturbations.

## Check

Agreement at or above the gate threshold (for example all copies agree) before the verdict counts.

## Failure clue

Different answers for frames a person cannot tell apart.

## Provenance

post:1990444804363407763

## Linked from

- [Validate a judge metric against labelled examples](validate-a-judge-metric-against-labelled-examples.md) (`method:validate-a-judge-metric-against-labelled-examples`) alternative to this
