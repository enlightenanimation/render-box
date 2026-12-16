# Loop localized patch steps until build and tests pass

Method · `method:loop-localized-patch-steps-until-build-and-tests-pass`

Drive a code migration as a written plan of ordered steps with file ownership tiers, apply one small step per iteration with a receipt, and repeat until the build and tests pass or an iteration cap is hit; then present a diff for accept, reject or partial.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/plugins/_official/scenarios/od-code-migration/SKILL.md
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: build until green, code migration loop, devloop

## When to use

An agent must rewrite or migrate an existing codebase (or tune a design inside one) and the result must stay reviewable.

## Decide

Stop on (build passing and tests passing) or iterations >= 8; refuse shell-tier files unless the step is high risk and confirmed; never edit tests to make them pass.

## Inputs

Repository snapshot (file index, components, routes), token map, plan steps with files, rationale and risk.

## Method

1) Snapshot the repo once into an index. 2) Write plan.md, ownership tiers (leaf, shared, route, shell) and steps.json. 3) Each iteration: take the next pending step, edit only its files minimally, write a receipt. 4) After a completed step run typecheck and tests, record build.passing and tests.passing. 5) Loop until the stop rule. 6) Render the accumulated diff and capture the user's decision; roll back rejected files only within the plan's file set.

## Expected artifact

Edited repo, per-step receipts, build-test report and log, diff.patch with a decision file.

## Check

The final build-test report shows both passing; every changed file belongs to some step's file list.

## Failure clue

Whole-file rewrites; tests marked skipped without a reason; failing tests fixed by editing the tests.

## Provenance

nexu-io/open-design plugins/_official/atoms/{code-import,rewrite-plan,patch-edit,build-test,diff-review}/SKILL.md @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:loop-localized-patch-steps-until-build-and-tests-pass provenance names 'nexu io open design'
