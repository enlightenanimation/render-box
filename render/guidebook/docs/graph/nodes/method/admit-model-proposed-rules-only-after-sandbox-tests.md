# Admit model-proposed rules only after sandbox tests

Method · `method:admit-model-proposed-rules-only-after-sandbox-tests`

Let the model add rules but never change existing behaviour; accept a rule only after it passes tests in a sandbox.

- Source: https://github.com/sihanxu/openworld/blob/0863ec8c3a718ab29ded4096a391c555f3d38a88/README.md
- Status: proposed
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/SihanXU/openworld)
- Also called: admit model-proposed rules only after sandbox tests

## When to use

A simulation or game meets an action its rules do not cover and a language model may write the missing rule.

## Decide

Let the model add rules but never change existing behaviour; accept a rule only after it passes tests in a sandbox.

## Inputs

Current rule set and its test suite; the uncovered action.

## Method

Ask the model for a rule covering only the new action; run it in a sandbox against the existing tests and the new case; reject it if any existing outcome changes; store accepted rules so later runs reuse them.

## Expected artifact

Versioned rule added to a shared rule set with its tests.

## Check

All prior tests still pass and the new case now resolves deterministically.

## Failure clue

A new rule silently alters an older outcome, or the same action resolves differently between players.

## Provenance

repo:sihanxu/openworld; saved reference

## Linked from

- [OpenWorld RPG](../repo/sihanxu--openworld.md) (`repo:sihanxu/openworld`) implements this
