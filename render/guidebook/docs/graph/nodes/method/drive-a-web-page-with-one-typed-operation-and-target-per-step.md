# Drive a web page with one typed operation and target per step

Method · `method:drive-a-web-page-with-one-typed-operation-and-target-per-step`

Fast browser agent loop: index the page's interactive elements, ask the model for one operation with operation-specific target fields in a single typed request, execute it, repeat; no site-specific plans.

- Source: https://github.com/browser-use/jev-ultrafast/blob/86e0096bf086cc327dccfc365e6cf06af38ac7e6/AGENTS.md
- First published 2026-09-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/browser-use/jev-ultrafast)
- Also called: browser agent loop, indexed elements, jev ultrafast, typed action
- 'jev ultrafast' also names, in rank order: `repo:browser-use/jev-ultrafast`

## When to use

A natural-language goal must be completed on an arbitrary website with low latency.

## Decide

One request per step that picks the operation and its target; consume only the chosen operation's target fields.

## Inputs

Goal text; live page.

## Method

1) Snapshot the page into indexed elements. 2) Send goal + elements to a typed schema with an operation head and per-operation target heads. 3) Execute the selected operation on the mapped element. 4) Loop until done.

## Expected artifact

Completed task and an action log.

## Check

Goal state reached; every target index maps to a real element.

## Failure clue

Hardcoded field values or site plans creeping in; reading target fields of unselected operations.

## Provenance

browser-use/jev-ultrafast AGENTS.md

## Links

- part of [jev-ultrafast](../repo/browser-use--jev-ultrafast.md) (`repo:browser-use/jev-ultrafast`): method:drive-a-web-page-with-one-typed-operation-and-target-per-step provenance names 'browser use jev ultrafast'
