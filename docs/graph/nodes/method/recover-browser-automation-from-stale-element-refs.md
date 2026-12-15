# Recover browser automation from stale element refs

Method · `method:recover-browser-automation-from-stale-element-refs`

Drive multi-step web flows by snapshotting the page into element refs, acting on refs, and re-snapshotting after navigation or timeouts instead of reusing old refs.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/taxonomy.yaml
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: browser agent, stale ref, web automation

## When to use

An agent operates a web page over several steps and actions start failing.

## Decide

Treat refs as valid only for the snapshot that produced them.

## Inputs

Browser tool with snapshot and act calls, target flow.

## Method

Snapshot, pick refs, act; after any navigation, re-render or timeout take a new snapshot; manage tabs explicitly; check login state before a flow; on failure re-snapshot and retry once before escalating.

## Expected artifact

A completed flow with a snapshot trail.

## Check

Final snapshot shows the expected state.

## Failure clue

Clicking a ref from a previous page, acting in the wrong tab.

## Provenance

repo:openclaw/openclaw extensions/browser/skills/browser-automation/SKILL.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:recover-browser-automation-from-stale-element-refs provenance names 'openclaw openclaw'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in openclaw/openclaw at b379392a9a8f: extensions/browser/skills/browser-automation/SKILL.md names 'playwright'
