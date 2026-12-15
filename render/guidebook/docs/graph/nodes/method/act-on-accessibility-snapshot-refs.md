# Drive a browser by accessibility snapshot and element refs

Method · `method:act-on-accessibility-snapshot-refs`

Keep one browser open across shell calls; take a compact accessibility snapshot that labels interactive elements with short refs, act on refs, and re-snapshot after each page change; the same works for Electron apps through CDP.

- Source: https://github.com/vercel-labs/agent-browser/blob/a542c248bd03f90d1b40062ebd93b022c5eb896b/CHANGELOG.md
- First published 2026-01-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/vercel-labs/agent-browser)
- Also called: @e refs, agent browser cli, snapshot and ref
- 'agent browser cli' also names, in rank order: `repo:vercel-labs/agent-browser`

## When to use

An agent must operate a website or Electron app reliably from a shell.

## Decide

Act on refs from the latest snapshot rather than pixel coordinates or brittle selectors.

## Inputs

URL or app, task steps.

## Method

1. Open the page. 2. Snapshot interactive elements. 3. Click, fill or select by ref. 4. Re-snapshot after navigation or DOM change. 5. Screenshot or extract text as evidence.

## Expected artifact

Completed task plus screenshots or extracted data.

## Check

Each action targets a ref present in the latest snapshot; final screenshot shows the success signal.

## Failure clue

Clicks miss: refs from an old snapshot were reused after the page changed.

## Provenance

vercel-labs/agent-browser skill-data/core/SKILL.md

## Links

- part of [agent-browser](../repo/vercel-labs--agent-browser.md) (`repo:vercel-labs/agent-browser`): method:act-on-accessibility-snapshot-refs provenance names 'vercel labs agent browser'

## Linked from

- [Dogfood a web app with exploratory passes and evidence per issue](exploratory-dogfood-qa-with-evidence.md) (`method:exploratory-dogfood-qa-with-evidence`) uses this
