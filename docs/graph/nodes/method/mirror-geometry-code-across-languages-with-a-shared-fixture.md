# Keep mirrored geometry code in two languages equal through one fixture

Method · `method:mirror-geometry-code-across-languages-with-a-shared-fixture`

When the same projection math runs in a Python backend and a TypeScript front end, keep both as line-for-line mirrors and gate them with a shared JSON fixture both test suites must reproduce.

- Also called: cross-language parity fixture, geometry parity

## When to use

Server and client both compute world geometry for the same scene.

## Decide

One fixture is the truth; change both sides in the same commit.

## Inputs

Python and TS geometry modules, shared fixture JSON.

## Method

1. Generate fixture cases. 2. Test each language against them. 3. Run the parity eval in the free merge gate.

## Expected artifact

Matching outputs in both languages.

## Check

Parity eval passes in CI.

## Failure clue

Front-end overlays drift from backend picks: one mirror changed alone.

## Provenance

eren23/openflipbook .cursor/rules/openflipbook.mdc

## Links

- part of [openflipbook](../repo/eren23--openflipbook.md) (`repo:eren23/openflipbook`)
