# Content-address render passes for incremental re-render

Method · `method:content-address-render-passes-for-incremental-rerender`

Make an offline render a pure function: route it through a pass graph, key each pass by a hash of label, pipeline and shader identity, uniform bytes, input keys and capability/engine fingerprints, and reuse cached outputs only on exact key match.

- Source: https://github.com/milos-agathon/forge3d/blob/85b620c58c88c483c0e221381b3cce212cc53df5/docs/prompts/fable5-moonshots/17-anamnesis.md
- First published 2025-07-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/milos-agathon/forge3d)
- Also called: bazel for rendering, content addressed frames, incremental rerender, render cache

## When to use

Long frame sequences are re-rendered from scratch after small edits (a label, one camera key).

## Decide

Only cache when rendering is bit-exact for the same inputs; when unsure, recompute. A false hit is a correctness bug, a false miss only a speed bug.

## Inputs

A deterministic renderer, a pass graph with declared reads/writes, a bounded on-disk store.

## Method

Declare each pass with a stable label, its reads and writes, pipeline and shader module identity and uniform blob. Compute the key as a hash of a version tag, label, pipeline hash, uniform bytes, the sorted keys of its inputs, the GPU capability fingerprint and the engine build fingerprint. Store self-describing entries with LRU eviction under a byte cap. Keep the cache off by default so output is byte-identical without it. Test by editing one input and confirming only dependent passes re-run.

## Expected artifact

Frames identical to an uncached render, with a log of hits and misses per pass.

## Check

Cached and uncached renders hash equal; a one-label change re-runs only the passes that read it.

## Failure clue

Different GPU or driver reuses another machine's cache entry because capability was missing from the key.

## Provenance

milos-agathon/forge3d docs/prompts/fable5-moonshots/17-anamnesis.md; docs/anamnesis.md

## Links

- part of [forge3d](../repo/milos-agathon--forge3d.md) (`repo:milos-agathon/forge3d`): method:content-address-render-passes-for-incremental-rerender provenance names 'milos agathon forge3d'

## Linked from

- [forge3d golden, determinism and torture-atlas gates](../verifier/forge3d-golden-determinism-and-torture-atlas.md) (`verifier:forge3d-golden-determinism-and-torture-atlas`) verifies this
