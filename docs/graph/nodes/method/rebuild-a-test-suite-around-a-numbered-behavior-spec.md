# Rebuild a test suite around a numbered behavior spec

Method · `method:rebuild-a-test-suite-around-a-numbered-behavior-spec`

Derive SPEC.md from the implementation as numbered rules with stable ids, then rewrite unit tests so each cites the rule it expresses, making coverage greppable both ways.

- Source: https://github.com/tldraw/tldraw/blob/ae0ca9ff4d5e908db3f8d33508e539414f45b45b/skills/spec-driven-tests/SKILL.md
- First published 2021-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/tldraw/tldraw)
- Also called: SPEC.md, rule ids, spec-driven tests

## When to use

A package's tests are duplicated, implementation-coupled or of unclear coverage.

## Decide

Spec observed behavior from source, not from old tests or docs; flag quirks for human judgment rather than silently fixing them.

## Inputs

Package source, existing tests and counts.

## Method

Record baseline test counts (fuzz suites untouched); read all source; write numbered rules grouped by section; write one test per rule citing its id; list rules without tests and tests without rules; report quirks in the PR.

## Expected artifact

SPEC.md plus a test suite with rule ids in test names.

## Check

Grep each rule id: every rule has a test; every test cites a rule.

## Failure clue

Spec copied from docs, rules prescribing ideal behavior, fuzz suites rewritten.

## Provenance

repo:tldraw/tldraw skills/spec-driven-tests/SKILL.md

## Links

- part of [tldraw](../repo/tldraw--tldraw.md) (`repo:tldraw/tldraw`): method:rebuild-a-test-suite-around-a-numbered-behavior-spec provenance names 'tldraw tldraw'
