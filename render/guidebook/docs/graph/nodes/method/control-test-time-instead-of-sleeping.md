# Control test time instead of sleeping

Method · `method:control-test-time-instead-of-sleeping`

Make UI and unit tests fast and stable by injecting clocks, waiting on observable state or frames with deadlines, and diagnosing CI flakes from artifacts instead of adding sleeps or retries.

- Source: https://github.com/anomalyco/opencode/blob/a93e3ba50506ca25f701c7630b2a48f16f6d44a3/.opencode/skills/unit-tests/SKILL.md
- First published 2025-04-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/anomalyco/opencode)
- Also called: e2e flake, fake timers, flaky test, wait for frame
- 'flaky test' also names, in rank order: `method:classify-a-ci-failure-as-transient-or-real-before-rerunning`

## When to use

A test times out on slow CI, fails only on one OS, or passes on retry.

## Decide

Replace wall-clock waits with an injected clock or a state predicate with a deadline; never assert wall-clock speed.

## Inputs

Test code, injectable clock, frame or DOM predicates, CI artifacts.

## Method

Inject the clock or use the runner's system-time control. Wait for visible state or a rendered frame, bounded by a deadline rather than attempt counts. Isolate temp dirs and process state per test. Spawn fewer subprocesses. When CI flakes, read traces and screenshots first and reproduce with the CI's timing.

## Expected artifact

Deterministic tests within the suite time budget.

## Check

Repeat the test many times and under CI-like slowdown; it passes every time.

## Failure clue

A sleep in a test, an assertion on elapsed time, or a frame-predicate timeout.

## Provenance

anomalyco/opencode .opencode/skills/{unit-tests,tui-tests,app-e2e-tests,component-tests}

## Links

- part of [opencode (source)](../repo/anomalyco--opencode.md) (`repo:anomalyco/opencode`): method:control-test-time-instead-of-sleeping provenance names 'anomalyco opencode'
- uses [Gate each new test on a credible regression](gate-each-new-test-on-a-credible-regression.md) (`method:gate-each-new-test-on-a-credible-regression`): read in anomalyco/opencode at a93e3ba50506: packages/app/AGENTS.md names 'regression test'
