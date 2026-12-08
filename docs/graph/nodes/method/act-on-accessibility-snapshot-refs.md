# Drive a browser by accessibility snapshot and element refs

Method · `method:act-on-accessibility-snapshot-refs`

Keep one browser open across shell calls; take a compact accessibility snapshot that labels interactive elements with short refs, act on refs, and re-snapshot after each page change; the same works for Electron apps through CDP.

- Also called: @e refs, agent browser cli, snapshot and ref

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

- part of [agent-browser](../repo/vercel-labs--agent-browser.md) (`repo:vercel-labs/agent-browser`)
- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`)

## Linked from

- [Dogfood a web app with exploratory passes and evidence per issue](exploratory-dogfood-qa-with-evidence.md) (`method:exploratory-dogfood-qa-with-evidence`) uses this
