# Record each decision as a one-line file in a greppable ledger

Method · `method:record-each-decision-as-a-one-line-file-in-a-greppable-ledger`

One dated file per live decision with a one-line ruling and reason, under 4,000 bytes, superseded in place, never provisional; agents grep the folder before planning and a lint check enforces the shape.

- Source: https://github.com/new-altitude/oddboro/blob/653d92456fc8970c562beaccd250a87470a3667e/docs/decisions/CLAUDE.md
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/New-Altitude/Oddboro)
- Also called: adr one line, agent decision log, decision ledger

## When to use

Agents keep re-deciding settled questions or reading stale design docs.

## Decide

Only live decisions stay; docs carry a status (proposed, ratified, built, historical).

## Inputs

Decision headline, area, reason, pointer to detail.

## Method

1) Name file date_area_slug. 2) Write one line. 3) Supersede by editing in place. 4) Lint name, size, uniqueness and provisional words.

## Expected artifact

docs/decisions folder.

## Check

Ledger check passes; grep for a keyword finds the ruling.

## Failure clue

Provisional entries; decisions hidden in instruction files.

## Provenance

https://github.com/New-Altitude/Oddboro/blob/653d92456fc8970c562beaccd250a87470a3667e/docs/decisions/CLAUDE.md

## Links

- part of [Oddboro](../repo/new-altitude--oddboro.md) (`repo:new-altitude/oddboro`): method:record-each-decision-as-a-one-line-file-in-a-greppable-ledger provenance names 'new altitude oddboro'
