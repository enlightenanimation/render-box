# Drive a browser by writing Python in a persistent REPL over CDP

Method · `method:drive-a-browser-by-writing-python-in-a-persistent-repl-over-cdp`

Instead of picking one action per step from a DOM dump, the agent writes code in a persistent Python session with browser helpers and raw CDP, finds elements via the accessibility tree and verifies every change.

- Source: https://github.com/browser-use/browser-use/blob/8ced75f8f0816c9ffdada6ac51840b038bc2d0b2/browser_use/agent/prompt.py
- First published 2024-10-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/browser-use/browser-use)
- Also called: browser harness, cdp repl agent, code-writing browser agent

## When to use

An agent must operate a web page (forms, logged-in sessions, JS-rendered content) as part of a task.

## Decide

Give the model one python tool in a persistent worker process; discover through the accessibility tree; click by real input events at box-model centres; check state after each mutation.

## Inputs

Task text, browser connection (local Chrome or CDP url), workspace folder.

## Method

1) Start a child REPL process with helpers (new_tab, js, cdp, click_at_xy, type_text, screenshot). 2) Discover with Accessibility.getFullAXTree filtered in Python. 3) Scroll a node into view, get its box model and click its centre. 4) Never click through overlays or disabled controls. 5) After every action read the resulting state. 6) Kill and restart the worker on cell timeout; files and browser state survive. 7) Return a result checked against observed evidence. Test the loop with a real headless Chrome and a scripted stand-in model.

## Expected artifact

Task result plus workspace files and a transcript.

## Check

Each claimed outcome is backed by a page read or screenshot taken after the action.

## Failure clue

Stale node ids after navigation, clicks landing on overlays, repeated full DOM dumps blowing context.

## Provenance

browser-use/browser-use browser_use/agent/prompt.py and AGENTS.md

## Links

- alternative to [Playwright](../tool/playwright.md) (`tool:playwright`): raw CDP helpers without a selector engine
- part of [browser-use](../repo/browser-use--browser-use.md) (`repo:browser-use/browser-use`): method:drive-a-browser-by-writing-python-in-a-persistent-repl-over-cdp provenance names 'browser use browser use'

## Linked from

- [Fetch before browsing, and own only your tabs in parallel browser agents](fetch-before-browsing-and-own-only-your-tabs-in-parallel-browser-agents.md) (`method:fetch-before-browsing-and-own-only-your-tabs-in-parallel-browser-agents`) uses this
