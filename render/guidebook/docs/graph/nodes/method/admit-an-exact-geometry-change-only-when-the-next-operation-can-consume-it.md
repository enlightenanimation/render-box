# Admit an exact-geometry change only when the next operation can consume it

Method · `method:admit-an-exact-geometry-change-only-when-the-next-operation-can-consume-it`

For CAD and geometry kernels, state the input domain, output carrier, outcome vocabulary and resource budget first, start from a failing acceptance test, and accept a result only if the next supported operation can use it without losing meaning or evidence.

- Source: https://github.com/timschmidt/csgrs/blob/b2a80ce8558f4a7f1edf3bcfa07a2d9e03f1fc94/docs/admission.md
- First published 2025-01-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/timschmidt/csgrs)
- Also called: cad kernel acceptance, certified boolean, exact geometry admission, operation closure

## When to use

Adding or changing a boolean, offset, fillet, predicate, importer or cache in a geometry kernel, or an agent writing geometry programs that chain operations.

## Decide

Order: exactness, then completeness, then performance, memory and size; a faster path that changes an answer or rejects supported input fails.

## Inputs

The owning layer, the property it touches, affected consumers and a failing or missing test.

## Method

Reproduce the issue on the current revision. Write down the domain (including empty, degenerate, coincident, tangent and nested inputs), the output carrier, distinct outcomes (empty result, invalid input, unsupported representation, undecided predicate, exhausted budget), and precision and work limits with units. Implement the smallest change; then feed the output into the next operation (repeated composition, export, re-import) in a test. Never weaken tests or fixtures to pass. Record what ran, what passed and the evidence for any claim.

## Expected artifact

A change with acceptance tests that chain operations and an evidence record.

## Check

Composition tests pass (op output -> next op -> export -> import) and every outcome type is distinguishable in results.

## Failure clue

Result can be drawn but the next boolean or export rejects it, or a budget exhaustion is reported as an empty solid.

## Provenance

timschmidt/csgrs AGENTS.md; docs/admission.md; properties.md

## Links

- part of [csgrs (Hyper geometry stack)](../repo/timschmidt--csgrs.md) (`repo:timschmidt/csgrs`): method:admit-an-exact-geometry-change-only-when-the-next-operation-can-consume-it provenance names 'timschmidt csgrs'
- uses [STEP (ISO 10303)](../format/step.md) (`format:step`): read in timschmidt/csgrs at b2a80ce8558f: AGENTS.md names 'step'

## Linked from

- [Cross-kernel CAD boolean benchmark](../verifier/cross-kernel-cad-boolean-benchmark.md) (`verifier:cross-kernel-cad-boolean-benchmark`) verifies this
