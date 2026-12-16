# Reverse-engineer a CAD format from one-edit save pairs

Method · `method:reverse-engineer-a-cad-format-from-one-edit-save-pairs`

Learn an undocumented CAD record by saving a model before and after one edit, separating save noise by a no-edit resave, then confirming the reading against the same model exported to STEP.

- Source: https://github.com/cadmpeg/cadmpeg/blob/691731eca5c2705ba6776b004e5ef39692469cff/docs/agents/solid-edge.md
- First published 2026-07-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/cadmpeg/cadmpeg)
- Also called: before/after save diff, byte diff CAD, format reverse engineering, proprietary CAD decoding

## When to use

A native file format (CAD, scene, project) has no public specification and the needed field is unknown.

## Decide

Change exactly one control per pair; treat spans that also change on a plain resave as noise; accept a hypothesis only if it holds on every attached file.

## Inputs

A base native file, the same file after one edit, a second save of the base with no edit, and neutral exports (STEP) of each.

## Method

Extract every stream of each container; compare before against after and against the no-edit resave; read the changed spans as hex and structs; state a hypothesis with boundary, tag, width, byte order, count, scope and unit; implement the reading; decode native and STEP exports and compare counts and measurements.

## Expected artifact

A decoder reading for the record plus a settled spec entry and a layout-table row.

## Check

Decoded native geometry measures the same as the STEP export within tolerance; the hypothesis holds on all pairs.

## Failure clue

A field that only matches one file, or a span that changes on the no-edit resave (save noise mistaken for data).

## Provenance

cadmpeg docs/agents/solid-edge.md and AGENTS.md at 691731e

## Links

- part of [cadmpeg](../repo/cadmpeg--cadmpeg.md) (`repo:cadmpeg/cadmpeg`): method:reverse-engineer-a-cad-format-from-one-edit-save-pairs provenance names 'cadmpeg'
- uses [STEP (ISO 10303)](../format/step.md) (`format:step`): method:reverse-engineer-a-cad-format-from-one-edit-save-pairs summary names 'step'

## Linked from

- [Native CAD decode against its STEP export](../verifier/native-cad-decode-vs-step-export-geometry-diff.md) (`verifier:native-cad-decode-vs-step-export-geometry-diff`) verifies this
