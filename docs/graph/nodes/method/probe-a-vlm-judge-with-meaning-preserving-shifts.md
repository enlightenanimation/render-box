# Probe a VLM judge with meaning-preserving shifts

Method · `method:probe-a-vlm-judge-with-meaning-preserving-shifts`

Ask the same question about an image and slightly shifted copies. Compare the answers to test visual stability before relying on a verdict.

- Source: https://arxiv.org/html/2511.11206v1
- First published 2025-11-14 (day; first version of the paper) · [source](https://arxiv.org/abs/2511.11206v1)
- Also called: model vote robustness, one pixel shift, vlm judge stability

## When to use

A gate or measure uses a VLM answer about a rendered frame.

## Decide

Accept the VLM verdict only if it holds across small meaning-preserving perturbations; otherwise fall back to a pixel measure or a human look.

## Inputs

An image, a fixed question with a limited answer set and image variants that preserve the question’s meaning.

## Method

Keep the question fixed and collect the answer for each variant, including the original. Record how often answers differ. Identical answers give zero answer entropy.

## Expected artifact

Verdict plus agreement ratio across perturbations.

## Check

Agreement at or above the gate threshold (for example all copies agree) before the verdict counts.

## Failure clue

Different answers for frames a person cannot tell apart.

## Provenance

Rosenfeld, Glazer and Fetaya, Questioning the Stability of Visual Question Answering, sections 3.1–3.2 and 4.1. The acceptance threshold is a local choice.
