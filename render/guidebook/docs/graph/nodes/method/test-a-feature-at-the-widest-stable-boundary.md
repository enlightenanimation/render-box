# Test a feature at the widest stable boundary

Method · `method:test-a-feature-at-the-widest-stable-boundary`

Choose test coverage by the failure a user would notice: render a frame, run the command, read the persisted source; keep unit tests for genuinely complex pure logic.

- Source: https://github.com/remotion-dev/remotion/blob/890e728285d75657a411bc45994958a0026c0dd4/.agents/skills/writing-tests/SKILL.md
- First published 2020-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/remotion-dev/remotion)
- Also called: integration test, test audit, test boundary, test value
- 'test audit' also names, in rank order: `method:gate-each-new-test-on-a-credible-regression`

## When to use

Writing, reviewing or pruning tests for a renderer, editor or pipeline change.

## Decide

Prefer one integration workflow at the widest boundary that reproduces the failure cheaply; unit tests only for parsers, maths and state machines.

## Inputs

The change, its user-visible contract, existing suites.

## Method

Ask what failure a user would see, which boundary reproduces it, whether an existing workflow can be extended, and whether the test would fail if the entry point stopped calling the code; assert positive observable outcomes (pixels, files, exit codes, events); drop tests that duplicate one code path.

## Expected artifact

A small number of outcome-asserting tests.

## Check

Disconnect the feature and confirm the test fails.

## Failure clue

Tests that stay green when the feature is unplugged; only "does not throw" assertions; coverage counts used as quality.

## Provenance

remotion-dev/remotion .agents/skills/writing-tests/SKILL.md; isaac-sim/IsaacLab skills/developer/test-audit/SKILL.md

## Links

- part of [Remotion](../repo/remotion-dev--remotion.md) (`repo:remotion-dev/remotion`): method:test-a-feature-at-the-widest-stable-boundary provenance names 'remotion dev remotion'
