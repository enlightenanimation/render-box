# Classify a CI failure as transient or real before rerunning

Method · `method:classify-a-ci-failure-as-transient-or-real-before-rerunning`

Read the failing step log first and decide whether it is an upstream or infrastructure blip (rerun) or a code or data bug (investigate).

- Source: https://github.com/asdfghj1237890/mini-macau
- Also called: CI triage, flaky test, rerun policy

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

- part of [mini-macau](../repo/asdfghj1237890--mini-macau.md) (`repo:asdfghj1237890/mini-macau`)
