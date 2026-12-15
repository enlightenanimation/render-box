# Stabilize a flaky test without weakening its assertion

Method · `method:stabilize-a-flaky-test-without-weakening-its-assertion`

Reproduce the flake by repetition, find the nondeterminism (timing, order, shared state), and fix it with the smallest change that keeps every assertion; classify stale CI failures before acting.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/deflake/SKILL.md
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: ci flake patrol, deflake, flaky test fix

## When to use

A test fails intermittently or several stale PRs carry red CI.

## Decide

Keep the assertion; fix the source of nondeterminism; for a batch, choose rerun, fix or report per failure.

## Inputs

Failing test, CI logs, a loop runner.

## Method

Run the test many times to get a failure rate; read the failure for the race or order dependence; make timing explicit (await the event, fake timers, isolate state); rerun the loop to show the rate is zero.

## Expected artifact

A minimal patch and the before/after failure counts.

## Check

Repeated runs pass with the original assertions intact.

## Failure clue

The fix adds sleeps, retries or loosens an expected value.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/deflake/SKILL.md; https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/ci-flaky-patrol/SKILL.md

## Links

- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:stabilize-a-flaky-test-without-weakening-its-assertion provenance names 'qwenlm qwen code'
