# Split a god file with byte-equal and console-clean gates

Method · `method:split-a-god-file-with-byte-equal-and-console-clean-gates`

Break a huge single-file app into ordered modules by deterministic line slicing at verified statement boundaries, gated by a byte-equivalence diff of the concatenation and a headless load with no console errors.

- Source: https://github.com/jasonkneen/tiny-world-builder/blob/9b92e1b86e49275e881cea56f4eeb3d23f8877ce/.claude/workflows/split-god-file.js
- First published 2026-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/jasonkneen/tiny-world-builder)
- Also called: byte-equivalence gate, module split workflow, refactor large file

## When to use

A generated or grown file is too large for agents to edit safely.

## Decide

Cut only at known-safe boundaries; extract mechanically, not by rewriting.

## Inputs

The source file, its section banners, a dev URL.

## Method

Parallel readers map sections and globals; plan contiguous split points; slice with sed and rewrite script tags on a branch; gate 1 concatenates modules and diffs against the original; gate 2 loads the page headless and requires a clean console.

## Expected artifact

Ordered module files whose concatenation equals the original.

## Check

Byte diff empty; headless console clean.

## Failure clue

Diff noise from edited lines; runtime errors from reordered globals.

## Provenance

tiny-world-builder .claude/workflows/split-god-file.js

## Links

- part of [Tiny World Builder](../repo/jasonkneen--tiny-world-builder.md) (`repo:jasonkneen/tiny-world-builder`): method:split-a-god-file-with-byte-equal-and-console-clean-gates provenance names 'tiny world builder'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in jasonkneen/tiny-world-builder at 9b92e1b86e49: .claude/workflows/split-god-file.js names 'playwright'
