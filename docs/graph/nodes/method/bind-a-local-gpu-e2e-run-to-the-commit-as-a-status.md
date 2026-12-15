# Bind a local GPU e2e run to the commit as a status

Method · `method:bind-a-local-gpu-e2e-run-to-the-commit-as-a-status`

When WebGL end-to-end tests are too slow on software-GL CI, run them on a real GPU locally and post pending/success/failure as a commit status that branch protection requires.

- Source: https://github.com/thkruz/keeptrack.space/blob/89245e25f5b212ab6dc9d73f42e5f3c0075adfc8/docs/CHANGELOG.md
- First published 2016-12-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/thkruz/keeptrack.space)
- Also called: local e2e gate, self-attested status check

## When to use

A WebGL app's browser suite is slow or meaningless on CI runners without a GPU.

## Decide

Keep CI for lint/unit/build; make GPU e2e a self-attested status bound to the exact SHA.

## Inputs

Pushed commit; Playwright suite; gh with status scope.

## Method

1. Read HEAD SHA. 2. Post pending status. 3. Run the suite. 4. Post success/failure to the same SHA. 5. Require that context on the protected branch; a new push clears it.

## Expected artifact

Commit status e2e/local on the PR head.

## Check

PR blocks until the status is green for its head SHA.

## Failure clue

Local merge creates an untested SHA that stays blocked; GPU-dependent tests marked local so CI pass says nothing about GPU performance.

## Provenance

thkruz/keeptrack.space docs/e2e-merge-gate.md

## Links

- part of [keeptrack.space](../repo/thkruz--keeptrack.space.md) (`repo:thkruz/keeptrack.space`): method:bind-a-local-gpu-e2e-run-to-the-commit-as-a-status provenance names 'thkruz keeptrack space'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): method:bind-a-local-gpu-e2e-run-to-the-commit-as-a-status inputs names 'playwright'
