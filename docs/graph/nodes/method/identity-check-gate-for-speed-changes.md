# Identity check before shipping a speed change

Method · `method:identity-check-gate-for-speed-changes`

Gate a performance change on byte-identical outputs for a fixed prompt set, so speed gains cannot silently change results.

- Source: https://github.com/Niko1221/Strata/blob/3c18849d1ec6a9d737c05a691b0f339f502da6e5/docs/RELEASE_GRID.md
- First published 2026-09-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/Niko1221/Strata)
- Also called: output identity check, regression equality gate

## When to use

An optimisation (kernel, cache, decode order, renderer speed-up) is meant to change speed only.

## Decide

Accept only if a fixed deterministic input set produces identical outputs before and after.

## Inputs

Fixed seed inputs (10+ prompts or scenes), old and new builds.

## Method

Run both builds on the same inputs with deterministic settings; compare outputs exactly (hash or text equality); report speed separately.

## Expected artifact

A table of input id, old hash, new hash, equal flag, old and new timing.

## Check

All hashes equal; any mismatch blocks the change.

## Failure clue

A speed gain with one differing output means the change altered numerics, not just speed.

## Provenance

saved reference (Strata 0.2.0-beta release, github.com/Niko1221/Strata)

## Links

- part of [Strata](../repo/niko1221--strata.md) (`repo:niko1221/strata`): method:identity-check-gate-for-speed-changes provenance names 'niko1221 strata'
