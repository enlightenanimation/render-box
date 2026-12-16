# Classify a CI failure as transient or real before rerunning

Method · `method:classify-a-ci-failure-as-transient-or-real-before-rerunning`

Read the failing step log first and decide whether it is an upstream or infrastructure blip (rerun) or a code or data bug (investigate).

- Source: https://github.com/asdfghj1237890/mini-macau/blob/f1f4d984b93097ec25028c7b8ad5fd808da301a8/.claude/commands/ci-triage.md
- First published 2026-04-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/asdfghj1237890/mini-macau)
- Also called: CI triage, flaky test, rerun policy
- 'flaky test' also names, in rank order: `method:control-test-time-instead-of-sleeping`

## When to use

A GitHub Actions run failed.

## Decide

Never rerun blindly and never edit code before classifying.

## Inputs

Run id or workflow name.

## Method

List recent failures, fetch the failed job and step log, match against transient signatures (timeouts, rate limits, upstream 5xx) versus assertion or data errors, then rerun or open investigation.

## Expected artifact

A stated classification and action.

## Check

A rerun of a transient failure passes; a real failure reproduces.

## Failure clue

Repeated reruns masking a real regression.

## Provenance

asdfghj1237890/mini-macau .claude/commands/ci-triage.md

## Links

- part of [mini-macau](../repo/asdfghj1237890--mini-macau.md) (`repo:asdfghj1237890/mini-macau`): method:classify-a-ci-failure-as-transient-or-real-before-rerunning provenance names 'asdfghj1237890 mini macau'
