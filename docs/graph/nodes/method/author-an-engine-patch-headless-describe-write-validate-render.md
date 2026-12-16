# Author an engine patch headless: describe, write, validate, render

Method · `method:author-an-engine-patch-headless-describe-write-validate-render`

For a node-graph audiovisual engine with a text patch format, ask the binary for each node schema, write the smallest patch, auto-lay it out, validate strictly, explain against intent, then render and read results as JSON.

- Source: https://github.com/n1m21n/infinite/blob/39ec718d970ba72913176c8c6ee0b07e9a7e9381/.claude/skills/infinite-patch-authoring/SKILL.md
- First published 2026-08-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/n1m21n/Infinite)
- Also called: .inf, describe validate render, headless node graph, infinite patch

## When to use

An agent must build or fix a patch for a node-based visual or audio engine without the UI.

## Decide

Never guess node names, keys or ranges: query the engine; keep untouched params at defaults.

## Inputs

Intent, the engine binary, node type names.

## Method

Describe each node type to JSON; write the minimal patch; run the layout tool and add comment nodes per band; validate (warnings are errors) until exit 0; run explain and compare with intent; render a frame, video or audio measurement headless (virtual display on Linux) and read the JSON result.

## Expected artifact

A validated patch file plus renders or measurements.

## Check

Strict validation exits 0; explain output matches intent; render produces non-empty output.

## Failure clue

Node names or ranges from memory; unvalidated patch handed over; stacked nodes at 0,0.

## Provenance

n1m21n/infinite .claude/skills/infinite-patch-authoring/SKILL.md, docs/headless/GUIDE.md

## Links

- part of [Infinite](../repo/n1m21n--infinite.md) (`repo:n1m21n/infinite`): method:author-an-engine-patch-headless-describe-write-validate-render provenance names 'n1m21n infinite'

## Linked from

- [Headless patch render goldens](../verifier/headless-patch-render-goldens.md) (`verifier:headless-patch-render-goldens`) verifies this
- [Mutate real patches through the headless engine](../verifier/mutate-real-patches-through-the-headless-engine.md) (`verifier:mutate-real-patches-through-the-headless-engine`) verifies this
