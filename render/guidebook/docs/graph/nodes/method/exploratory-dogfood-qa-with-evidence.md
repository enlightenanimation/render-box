# Dogfood a web app with exploratory passes and evidence per issue

Method · `method:exploratory-dogfood-qa-with-evidence`

Explore an app systematically by area, try normal and edge flows, and record each bug or UX issue with steps, screenshot and severity in a structured report.

- Source: https://github.com/vercel-labs/agent-browser/blob/a542c248bd03f90d1b40062ebd93b022c5eb896b/skill-data/dogfood/SKILL.md
- First published 2026-01-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/vercel-labs/agent-browser)
- Also called: bug hunt, dogfood, exploratory testing

## When to use

A web app needs QA beyond its automated tests.

## Decide

Cover areas breadth first; every finding needs reproduction evidence.

## Inputs

App URL, areas to cover, credentials for a test account.

## Method

1. Map the app areas. 2. Walk each flow with edge inputs. 3. Capture screenshot and console for each issue. 4. Rate severity. 5. Write the report.

## Expected artifact

An issue report with evidence.

## Check

Each issue reproduces from its steps.

## Failure clue

Report lists opinions without screenshots or steps.

## Provenance

vercel-labs/agent-browser skill-data/dogfood/SKILL.md

## Links

- part of [agent-browser](../repo/vercel-labs--agent-browser.md) (`repo:vercel-labs/agent-browser`): method:exploratory-dogfood-qa-with-evidence provenance names 'vercel labs agent browser'
- uses [Drive a browser by accessibility snapshot and element refs](act-on-accessibility-snapshot-refs.md) (`method:act-on-accessibility-snapshot-refs`): read in vercel-labs/agent-browser at a542c248bd03: skill-data/dogfood/SKILL.md

## Linked from

- [Dogfood an editor by finishing a real video each loop](dogfood-an-editor-by-finishing-a-real-video-each-loop.md) (`method:dogfood-an-editor-by-finishing-a-real-video-each-loop`) alternative to this
