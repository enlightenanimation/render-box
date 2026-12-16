# Compile a recorded user session into a failing Playwright regression

Method · `method:compile-a-recorded-session-into-a-failing-playwright-spec`

Record user intent in a few kilobytes without pixels, then compile it into a Playwright spec that stays red until the bug is fixed, using the strongest unique selector per element.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/witness/plugins/witness/skills/session-to-playwright/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: bug reproduction, playwright, session replay
- 'playwright' also names, in rank order: `tool:playwright`, `repo:microsoft/playwright`

## When to use

A bug report needs a reproducible failing test.

## Decide

Selector preference: test id, id, aria label, role plus name, text, name, placeholder, class, structural path; add test ids to raise confidence.

## Inputs

A recorded trace.

## Method

Install the recorder; capture the session with sensitive fields summarised by length only; compile; save the spec; read the replay confidence score; run it red; fix; run green.

## Expected artifact

A Playwright spec asserting the failure is gone.

## Check

The spec fails before the fix and passes after; confidence score reported.

## Failure clue

Low confidence means steps anchored on classes or structural paths.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/witness/plugins/witness/skills/session-to-playwright/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:compile-a-recorded-session-into-a-failing-playwright-spec provenance names 'nirholas three ws'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): method:compile-a-recorded-session-into-a-failing-playwright-spec summary names 'playwright'
