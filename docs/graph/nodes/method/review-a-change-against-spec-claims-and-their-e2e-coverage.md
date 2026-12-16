# Review a change against spec claims and their e2e coverage

Method · `method:review-a-change-against-spec-claims-and-their-e2e-coverage`

Treat written feature specs as the reference: a review checks correctness, that every touched spec claim has an end-to-end test that would fail if the behaviour broke, and that each finding was verified before reporting.

- Source: https://github.com/forget-c/jellyfish/blob/f85abf5bae79ab5bc17f2a2ea0d13b5e647e51ff/.agents/skills/code-review/SKILL.md
- First published 2026-03-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/Forget-C/Jellyfish)
- Also called: e2e review, spec claim coverage, verified review findings

## When to use

Reviewing changes to an interactive editor or tool with behaviour specs.

## Decide

Read specs of touched areas even when no spec changed; propose fixes, apply only on request.

## Inputs

Diff, commits, PR text, spec files, e2e suite.

## Method

Gather the change; check correctness against architecture; confirm each finding by following data and callers; map changed behaviour to spec claims; check each claim has a readable e2e test; flag unclear specs and stale known issues; review commit messages.

## Expected artifact

A review listing file, line and concrete fix per finding.

## Check

Every reported finding reproduces; every touched claim has a covering test.

## Failure clue

Tests that pass while the feature is broken; findings that cannot happen through any caller.

## Provenance

piskelapp/piskel .claude/skills/piskel-review/SKILL.md; e2e-tests/SKILL.md

## Links

- part of [Jellyfish](../repo/forget-c--jellyfish.md) (`repo:forget-c/jellyfish`): graph-locators.json: definition read in forget-c/jellyfish at f85abf5bae79ab5bc17f2a2ea0d13b5e647e51ff, .agents/skills/code-review/SKILL.md
- part of [piskel](../repo/piskelapp--piskel.md) (`repo:piskelapp/piskel`): method:review-a-change-against-spec-claims-and-their-e2e-coverage provenance names 'piskelapp piskel'
