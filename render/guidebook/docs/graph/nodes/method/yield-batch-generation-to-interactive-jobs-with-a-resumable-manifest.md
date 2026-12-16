# Yield batch generation to interactive jobs with a resumable manifest

Method · `method:yield-batch-generation-to-interactive-jobs-with-a-resumable-manifest`

Run large asset batches on a shared GPU fleet one job at a time, only while no interactive job waits, with a manifest so restarts skip finished items and a daily cap.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/awaiting-owner/178-forge-hardening-78-concurrency-and-queue-honesty.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: background jobs must not starve users, fairness gate, polite batch builder

## When to use

Bulk or scheduled generation shares capacity with people waiting live.

## Decide

Submit the next batch job only when the interactive queue for the bottleneck stage is empty; retry a failed asset once with a new seed, then exclude it with the reason.

## Inputs

Item list, job API, queue depth signal, daily cap.

## Method

Loop: check interactive queue; submit one; wait; validate; store outputs and record the outcome in a manifest; on restart read the manifest; stop at the cap; report pass rate by class and time per asset.

## Expected artifact

A manifest of items with status, outputs and reasons.

## Check

Unit test: an interactive request arriving mid-batch is served before the next batch item; restart regenerates nothing finished.

## Failure clue

Interactive wait times rise during batch runs; duplicate generations after a restart.

## Provenance

nirholas/three.ws@3c76d24 prompts/awaiting-owner/873-nvidia-23-scene-kit-from-one-prompt.md, 879-nvidia-29-open-simready-prop-dataset.md, 182-forge-hardening-82

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:yield-batch-generation-to-interactive-jobs-with-a-resumable-manifest provenance names 'nirholas three ws'
