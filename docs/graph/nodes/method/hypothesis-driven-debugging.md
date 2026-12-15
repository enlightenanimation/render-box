# Debug by falsifying hypotheses before writing any fix

Method · `method:hypothesis-driven-debugging`

Four phases (observe, hypothesise, experiment, conclude): no fix is written until an experiment gives evidence for the hypothesis, with a table of the excuses an agent uses to skip a phase.

- Source: https://github.com/lichamnesia/lich-skills/blob/ebbc355b6db90b445649efba9a58022d049c9ee2/skills/debug-hypothesis/SKILL.md
- First published 2026-04-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/LichAmnesia/lich-skills)
- Also called: falsify before fix, hypothesis debugging, scientific debugging

## When to use

A non-trivial bug: wrong output, crash, flaky test, regression, or a fix that already failed once.

## Decide

Gather evidence first; rank hypotheses; design an experiment that could disprove the top one.

## Inputs

Failing behaviour, logs, the code, a reproduction.

## Method

Record exact symptoms and a reproduction; list hypotheses with predictions; run the cheapest discriminating experiment; discard or confirm; only then write the fix and a regression test.

## Expected artifact

A confirmed cause, a fix and a regression test.

## Check

The reproduction fails before the fix and passes after; the experiment's result is recorded.

## Failure clue

Several fixes tried in a row without evidence; the bug returns after a 'fix'.

## Provenance

https://github.com/lichamnesia/lich-skills/blob/main/skills/debug-hypothesis/SKILL.md

## Links

- part of [lich-skills](../repo/lichamnesia--lich-skills.md) (`repo:lichamnesia/lich-skills`): method:hypothesis-driven-debugging provenance names 'lichamnesia lich skills'
