# Tier format parser tests by runtime and cost

Method · `method:tier-format-parser-tests-by-runtime-and-cost`

Run parser tests in one canonical runtime by default, mark the few that need Node or a browser, keep pull-request tests fast and offline, and move large fixtures, fuzz corpora and live services into separately named slow and external suites.

- Source: https://github.com/visgl/loaders.gl/blob/7965951d56551b5abfe4858a9bcf71b0348c19f1/AGENTS.md
- First published 2018-09-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/visgl/loaders.gl)
- Also called: canonical runtime tests, hermetic parser tests, test tiers slow external

## When to use

A library parses many file formats across browser and Node.

## Decide

Test an implementation exhaustively in its owning module; wrappers keep only focused conformance checks.

## Inputs

Format fixtures, parser modules, runtimes.

## Method

Name files by runtime (default canonical browser, explicit browser-only, cross-runtime, node-only) and by cost (slow for exhaustive matrices and big fixtures, external for live services); forbid network in fast and slow suites; avoid duplicating one fixture assertion across packages.

## Expected artifact

A test tree whose suffixes tell CI where and when each runs.

## Check

Fast suite passes offline; slow and external run on their own schedule.

## Failure clue

PR checks slow down or flake on network; the same fixture is asserted in three packages.

## Provenance

visgl/loaders.gl AGENTS.md test philosophy

## Links

- part of [loaders.gl](../repo/visgl--loaders.gl.md) (`repo:visgl/loaders.gl`): method:tier-format-parser-tests-by-runtime-and-cost provenance names 'visgl loaders gl'
