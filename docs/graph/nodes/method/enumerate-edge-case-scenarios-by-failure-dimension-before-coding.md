# Enumerate edge-case scenarios by failure dimension before coding

Method · `method:enumerate-edge-case-scenarios-by-failure-dimension-before-coding`

Decompose a proposed change across a fixed list of the project's known failure surfaces and produce a severity-ranked scenario table and BDD skeleton that become the spec and test matrix.

- Also called: bdd skeleton, edge cases, scenario matrix

## When to use

A new generation path, transport, auth, selector, data-layer or CLI surface change.

## Decide

Rank by severity; Critical and High become must-cover acceptance scenarios.

## Inputs

Change description and the project's failure-dimension list.

## Method

Walk each dimension, write concrete scenarios, rank them, emit Scenario blocks for the plan.

## Expected artifact

Severity-ranked table and BDD scenarios.

## Check

Every Critical scenario has a test before code.

## Failure clue

Tests cover only the happy path of the new surface.

## Provenance

https://github.com/ffroliva/gflow-cli skills/scenario/SKILL.md

## Links

- part of [gflow-cli](../repo/ffroliva--gflow-cli.md) (`repo:ffroliva/gflow-cli`)
