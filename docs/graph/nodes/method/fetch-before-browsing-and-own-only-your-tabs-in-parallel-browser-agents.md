# Fetch before browsing, and own only your tabs in parallel browser agents

Method · `method:fetch-before-browsing-and-own-only-your-tabs-in-parallel-browser-agents`

Use plain HTTP for public reads; open a browser only for interaction, login or JS. Each agent names itself, opens its own background tabs, never takes another agent's tab, marks tabs to keep and releases the rest at the end.

- Source: https://github.com/browser-use/browser-use
- Also called: browser skill, multi-agent browser, tab ownership

## When to use

Several agents or subagents share one browser, or a task might not need a browser at all.

## Decide

Escalate from fetch to browser only when fetch fails or interaction is needed; partition tabs by owner name.

## Inputs

Owner name per agent, browser daemon name.

## Method

1) Try curl or a fetch tool; use the browser if it returns a shell page or the task needs interaction. 2) Prefix commands with an owner name; same owner shares tabs. 3) Open a background tab first; never drive the person's tab unless switching to it explicitly. 4) Mark deliverable or handoff tabs. 5) Release unmarked tabs only when no follow-up is pending. 6) For remote browsers use one named daemon per parallel task and stop it by name.

## Expected artifact

Finished task with the person's tabs untouched and kept tabs marked.

## Check

list_tabs shows no tabs owned by a finished agent except marked ones.

## Failure clue

Two agents fighting over one tab; a remote browser left billing.

## Provenance

browser-use/browser-use browser_use/skills/browser-use/SKILL.md, skills/remote-browser/SKILL.md

## Links

- part of [browser-use](../repo/browser-use--browser-use.md) (`repo:browser-use/browser-use`)
- requires [Drive a browser by writing Python in a persistent REPL over CDP](drive-a-browser-by-writing-python-in-a-persistent-repl-over-cdp.md) (`method:drive-a-browser-by-writing-python-in-a-persistent-repl-over-cdp`)
