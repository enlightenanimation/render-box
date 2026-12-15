# Trace a sibling feature to find the whole edit set

Method · `method:trace-a-sibling-feature-to-find-the-whole-edit-set`

Before adding a capability, find an existing feature of the same shape and list every file it touches (implementation, header, registration, UI hook, settings, test, translations); that list is the edit set.

- Source: https://github.com/materializr-cad/materializr/blob/9a15d4ef6a923947e57d792e16ee8c41f92ff879/AGENTS.md
- First published 2026-05-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/materializr-cad/materializr)
- Also called: agent coding procedure, bug triage, edit set

## When to use

An agent adds a feature to a large app where one feature spans many files.

## Decide

Bugs: first decide whether the code is in the unit-testable core or the untestable UI half; pin core bugs with a failing test, verify UI bugs by running the app.

## Inputs

Codebase, a sibling feature.

## Method

Trace the sibling; read all touched files; implement across the whole set; add a test when in the core half.

## Expected artifact

A feature reachable from the UI and covered by tests.

## Check

Build passes and the feature appears in menus; core test fails before the fix and passes after.

## Failure clue

Stopping after one or two files; writing tests for UI layout bugs.

## Provenance

materializr-cad/materializr .agents/skills/add-a-feature, fix-a-bug

## Links

- part of [materializr](../repo/materializr-cad--materializr.md) (`repo:materializr-cad/materializr`): method:trace-a-sibling-feature-to-find-the-whole-edit-set provenance names 'materializr cad materializr'
