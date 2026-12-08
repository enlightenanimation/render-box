# Drive a web page with one typed operation and target per step

Method · `method:drive-a-web-page-with-one-typed-operation-and-target-per-step`

Fast browser agent loop: index the page's interactive elements, ask the model for one operation with operation-specific target fields in a single typed request, execute it, repeat; no site-specific plans.

- Also called: browser agent loop, indexed elements, jev ultrafast, typed action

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

- part of [jev-ultrafast](../repo/browser-use--jev-ultrafast.md) (`repo:browser-use/jev-ultrafast`)
