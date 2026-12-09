# Make tests reliable under CI concurrency and shared resources

Method · `method:make-tests-reliable-under-ci-concurrency-and-shared-resources`

Design tests for the real CI topology: isolate ports, temp dirs, clocks, process-global state and subprocesses, and wait for asynchronous teardown, so a test passing alone also passes in parallel.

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

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`)
