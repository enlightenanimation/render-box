# Keep format unknowns in open items with a settling save

Method · `method:keep-format-unknowns-in-open-items-with-a-settling-save`

Write a format specification as settled facts only, and keep each genuine unknown as a self-contained item with Question, Known, Need and the save that would settle it.

- Source: https://github.com/cadmpeg/cadmpeg/blob/691731eca5c2705ba6776b004e5ef39692469cff/docs/formats/README.md
- First published 2026-07-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/cadmpeg/cadmpeg)
- Also called: format specification writing, open items, unknowns list

## When to use

Documenting a reverse-engineered or partially understood format.

## Decide

Separate facts from unknowns; delete the item and write the answer into the spec in the same change once settled.

## Inputs

Decoder findings and the remaining questions.

## Method

State byte semantics as fact without file names or sample counts; for each unknown record the stored form in Known, and in Need the model to build, control to change and records to compare.

## Expected artifact

A specification plus an open-items file whose entries each name an experiment.

## Check

No open item refers to a single file location; every settled item is gone from the list.

## Failure clue

Specs hedged with sample provenance, or unknowns with no experiment that could close them.

## Provenance

cadmpeg docs/formats/README.md

## Links

- part of [cadmpeg](../repo/cadmpeg--cadmpeg.md) (`repo:cadmpeg/cadmpeg`): method:keep-format-unknowns-in-open-items-with-a-settling-save provenance names 'cadmpeg'
