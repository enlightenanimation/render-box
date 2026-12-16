# Make tests reliable under CI concurrency and shared resources

Method · `method:make-tests-reliable-under-ci-concurrency-and-shared-resources`

Design tests for the real CI topology: isolate ports, temp dirs, clocks, process-global state and subprocesses, and wait for asynchronous teardown, so a test passing alone also passes in parallel.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/skills/dsh-ci-test-reliability/SKILL.md
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: ci concurrency, flaky tests, test isolation

## When to use

A test touches network listeners, clocks, global state, subprocesses or shared host resources, or CI fails intermittently.

## Decide

Isolate each resource per test; replace sleeps with observable conditions; own and await every teardown.

## Inputs

The test, the CI parallelism settings, the resources it touches.

## Method

List shared resources; give each test its own instance or a lock; inject clocks; await child exit and listener close; reproduce flakes under parallel load before fixing.

## Expected artifact

Tests that pass under repeated parallel runs.

## Check

Run the suspect test many times under CI-like parallelism; zero failures.

## Failure clue

Port in use, leaked child process, or timing-dependent assertion only under load.

## Provenance

https://github.com/deepseek-ai/deepseek-harness .agents/skills/dsh-ci-test-reliability/SKILL.md

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:make-tests-reliable-under-ci-concurrency-and-shared-resources provenance names 'deepseek ai deepseek harness'
