# Decode the most likely reading and charge a named loss

Method · `method:decode-the-most-likely-reading-and-charge-a-named-loss`

When a file allows several readings, apply the most probable one and record a typed loss code naming the assumption, rather than dropping the value or failing.

- Source: https://github.com/cadmpeg/cadmpeg/blob/691731eca5c2705ba6776b004e5ef39692469cff/AGENTS.md
- First published 2026-07-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/cadmpeg/cadmpeg)
- Also called: assumption ledger, fidelity sidecar, loss code, lossy decode reporting

## When to use

A decoder or converter meets an ambiguous or partially understood value.

## Decide

Keep the value under the most likely interpretation and report the assumption; never silently drop a value that the likely reading can decode.

## Inputs

Parsed records, the set of possible interpretations, and a per-codec enum of loss codes.

## Method

Pick the most likely reading; emit a loss note from a closed enum whose family/detail string names the assumption; count a drop of a decodable value as a regression even when reported; surface the loss list in the decode report and sidecar.

## Expected artifact

A decoded document plus a machine-readable loss list naming each assumption.

## Check

Regression tests fail when a previously decoded value disappears; loss codes are members of the codec enum.

## Failure clue

Outputs with silently missing entities, or free-text loss messages nobody can count.

## Provenance

cadmpeg AGENTS.md, docs/architecture.md

## Links

- part of [cadmpeg](../repo/cadmpeg--cadmpeg.md) (`repo:cadmpeg/cadmpeg`): method:decode-the-most-likely-reading-and-charge-a-named-loss provenance names 'cadmpeg'

## Linked from

- [Golden decoded-IR snapshots per format](../verifier/golden-decoded-ir-snapshots.md) (`verifier:golden-decoded-ir-snapshots`) verifies this
