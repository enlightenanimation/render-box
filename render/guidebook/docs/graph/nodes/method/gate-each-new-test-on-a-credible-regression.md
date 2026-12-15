# Gate each new test on a credible regression

Method · `method:gate-each-new-test-on-a-credible-regression`

Before adding a test, name the observable behavior it protects and the realistic bug that would make it fail; reject tests that only restate the implementation.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/AGENTS.md
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: junk tests, regression test, test audit
- 'test audit' also names, in rank order: `method:test-a-feature-at-the-widest-stable-boundary`

## When to use

An agent writes or reviews tests for generated code.

## Decide

Keep a test only if a credible regression fails it for the intended reason and a behavior-preserving refactor does not.

## Inputs

Changed behavior, existing suite, candidate test.

## Method

Answer: what contract is protected, what bug breaks it, can an existing test already catch it, does it need a test-only seam. Test through the real caller; make the regression fail before the fix and pass after; reject self-comparisons, copied inventories, source greps and mocks that supply the asserted value.

## Expected artifact

A smaller suite where each test maps to a protected contract.

## Check

Revert the fix locally and confirm the new test fails for the stated reason.

## Failure clue

Tests that pass with the caller broken; expected values computed by the code under test.

## Provenance

repo:openclaw/openclaw .agents/skills/test-audit/SKILL.md, .agents/skills/openclaw-testing/SKILL.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:gate-each-new-test-on-a-credible-regression provenance names 'openclaw openclaw'

## Linked from

- [Control test time instead of sleeping](control-test-time-instead-of-sleeping.md) (`method:control-test-time-instead-of-sleeping`) uses this
