# Autonomously triage and fix only bounded, reproducible bugs

Method · `method:triage-and-fix-only-bounded-reproducible-bugs`

An unattended bug-fixing agent works one issue at a time, caps itself at five diagnostic experiments and five changed files, refuses architectural, dependency or product-decision changes, reproduces before fixing, and never merges, closes or force-pushes without authorisation.

- Source: https://github.com/xyz-tools/gcode-preview/blob/15239a1c525770bf7b8fa479d554e75db0a4952f/.agents/easy-bug-fixing/SKILL.md
- First published 2017-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/xyz-tools/gcode-preview)
- Also called: autonomous bug fixing, issue triage
- 'issue triage' also names, in rank order: `method:label-only-issue-triage-through-a-wrapped-cli`

## When to use

An agent is asked to sweep bug-labelled issues and submit fixes.

## Decide

Skip anything ambiguous or needing a maintainer decision; leave a note instead of a speculative PR.

## Inputs

Open bug issues; repository rules.

## Method

Filter issues; reproduce; diagnose within the experiment budget; fix within the file budget with a test; open a small PR; summarise skipped issues.

## Expected artifact

Small PRs each tied to a reproduced issue with a test.

## Check

Each PR has a failing-then-passing test and stays under the file cap.

## Failure clue

Repeated hypotheses beyond five mean the bug is not bounded.

## Provenance

https://github.com/xyz-tools/gcode-preview/blob/15239a1c525770bf7b8fa479d554e75db0a4952f/.agents/easy-bug-fixing/SKILL.md

## Links

- part of [gcode-preview](../repo/xyz-tools--gcode-preview.md) (`repo:xyz-tools/gcode-preview`): method:triage-and-fix-only-bounded-reproducible-bugs provenance names 'xyz tools gcode preview'
