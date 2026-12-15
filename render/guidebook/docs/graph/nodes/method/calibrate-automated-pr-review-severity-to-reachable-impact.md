# Calibrate automated PR review severity to reachable impact

Method · `method:calibrate-automated-pr-review-severity-to-reachable-impact`

Rules for an automated code reviewer: top severity needs both a path reachable in normal operation and a material consequence; documentation inaccuracies stay low; style is not reported; already-explained trade-offs are not re-raised.

- Source: https://github.com/thu-maic/openmaic/blob/1e614b3d203abe1058fa049a56866b15d201429c/CHANGELOG.md
- First published 2026-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/THU-MAIC/OpenMAIC)
- Also called: ai reviewer, code review rules, pr review severity

## When to use

An AI reviewer comments on every pull request and noise is drowning real findings.

## Decide

Grade by reachability times consequence; verify mount points, guards and config in the current commit before reporting.

## Inputs

Diff, PR description, existing threads.

## Method

Read the description; check reachability; assign severity by the rules; skip items explained in description or threads; on new commits report only newly introduced problems.

## Expected artifact

A short list of findings with justified severity.

## Check

No finding on unreachable paths; no repeat of answered threads.

## Failure clue

Extreme-scale or tiny race reports flagged critical.

## Provenance

thu-maic/openmaic AGENTS.md

## Links

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`): method:calibrate-automated-pr-review-severity-to-reachable-impact provenance names 'thu maic openmaic'
