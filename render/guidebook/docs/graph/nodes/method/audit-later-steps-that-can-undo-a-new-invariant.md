# Audit later steps that can undo a new invariant

Method · `method:audit-later-steps-that-can-undo-a-new-invariant`

When a fix establishes a guarantee, check every later control, branch or stage that runs after it and could silently break it, then search for the same undo shape in sibling code.

- Source: https://github.com/n1m21n/infinite/blob/39ec718d970ba72913176c8c6ee0b07e9a7e9381/.claude/skills/invariant-interaction-audit/SKILL.md
- First published 2026-08-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/n1m21n/Infinite)
- Also called: guarantee undone, invariant interaction audit, regression returns

## When to use

Shipping a fix that adds a guarantee, or a fixed bug that came back.

## Decide

Treat a returning bug as a downstream undo first, not a wrong fix.

## Inputs

The guarantee, the pipeline after the point it is set.

## Method

List every stage downstream of the guarantee; test each against it; grep siblings for the copied pattern; add a check that asserts the guarantee at the output.

## Expected artifact

List of undo points fixed plus an output-level assertion.

## Check

Assertion at the final output holds under all controls.

## Failure clue

Guarantee enforced mid-pipeline and broken by a later stage.

## Provenance

n1m21n/infinite .claude/skills/invariant-interaction-audit/SKILL.md

## Links

- part of [Infinite](../repo/n1m21n--infinite.md) (`repo:n1m21n/infinite`): method:audit-later-steps-that-can-undo-a-new-invariant provenance names 'n1m21n infinite'
