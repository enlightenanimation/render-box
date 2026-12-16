# Classify a failed UI test as regression, flake or drift

Method · `method:classify-a-failed-ui-test-as-regression-flake-or-drift`

Before changing a failing end-to-end test, gather its trace, error and run history, and classify it as a real regression, a flake, or environment or selector drift, citing evidence.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/.agents/skills/debugging-e2e-tests/SKILL.md
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: e2e failure triage, flaky test diagnosis

## When to use

A browser e2e test went red in CI or locally.

## Decide

Diagnose read-only first; apply a fix only as a separate step with its own run-until-green loop.

## Inputs

Failure link or name, Playwright trace and video, run history.

## Method

Download traces; read error and failing step; compare history across runs; classify; propose a fix with cited evidence; hand fix to the test-writing loop.

## Expected artifact

A short diagnosis naming class, cause and proposed fix.

## Check

The proposed fix passes repeated runs; the classification matches history.

## Failure clue

Retrying until green without a cause; editing tests during diagnosis.

## Provenance

comet-ml/opik @a9184e21 .agents/skills/debugging-e2e-tests/SKILL.md; investigate-e2e-failure; writing-e2e-tests

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:classify-a-failed-ui-test-as-regression-flake-or-drift provenance names 'comet ml opik'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): method:classify-a-failed-ui-test-as-regression-flake-or-drift inputs names 'playwright'
