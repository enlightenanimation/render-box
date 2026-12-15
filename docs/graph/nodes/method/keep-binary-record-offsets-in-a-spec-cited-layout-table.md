# Keep binary record offsets in a spec-cited layout table

Method · `method:keep-binary-record-offsets-in-a-spec-cited-layout-table`

Store every byte offset, width and record length of a binary format in one table whose rows cite a spec section, validate the arithmetic in a test, and generate code and docs from it.

- Source: https://github.com/cadmpeg/cadmpeg/blob/691731eca5c2705ba6776b004e5ef39692469cff/docs/layouts/README.md
- First published 2026-07-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/cadmpeg/cadmpeg)
- Also called: byte offset table, format spec numbers, generated record layouts, layout table

## When to use

A reader or writer for a binary format accumulates hand-typed offsets in prose and code.

## Decide

Numbers live in the table, semantics in the specification; generated files are never edited by hand.

## Inputs

A TOML table per format (records, fields, offsets, widths, endianness, spec anchors).

## Method

Write each record with LEN and field offsets plus a section and anchor phrase that must occur in that spec section; a test closes the arithmetic (no holes, no overlaps, declared endianness) and regenerates the rendered page and code constants; a set of deliberately invalid tables proves each rule fails.

## Expected artifact

Validated tables, generated layout constants and rendered spec pages.

## Check

The layout test passes and the invalid-fixture suite still fails on each broken table.

## Failure clue

Prose offsets that disagree with code, or a table edit committed without regeneration.

## Provenance

cadmpeg docs/layouts/README.md

## Links

- part of [cadmpeg](../repo/cadmpeg--cadmpeg.md) (`repo:cadmpeg/cadmpeg`): method:keep-binary-record-offsets-in-a-spec-cited-layout-table provenance names 'cadmpeg'
