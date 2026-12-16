# Drive a live disposable VM through UI automation

Method · `method:drive-a-live-disposable-vm-through-ui-automation`

Step-by-step loop in a live sandbox: start, push the build, launch, look and act with UI Automation and screenshots, read app errors, copy out artifacts, stop.

- Source: https://github.com/shanselman/sandbox-mcp/blob/57db757610cc9bd937786c8db608868a92d09d68/skills/windows-sandbox-interactive/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/shanselman/sandbox-mcp)
- Also called: interactive sandbox loop, live windows sandbox, ui automation agent

## When to use

Multi-step UI testing or reproducing a bug by hand inside an isolated machine.

## Decide

Use a live session only when one pass/fail run is not enough; keep network off when the app must not reach the internet.

## Inputs

A build, the steps to try.

## Method

Start and wait for readiness; copy the build in; launch GUI apps (exec for console); act through UI Automation, read screenshots; query crash errors since launch time; copy out logs and dumps; stop to destroy the VM.

## Expected artifact

Screenshots, logs and dumps on the host.

## Check

Errors query since launch is empty; expected UI state seen in screenshot.

## Failure clue

Long-running process started with exec blocks the loop.

## Provenance

skills/windows-sandbox-interactive/SKILL.md, shanselman/sandbox-mcp@57db7576

## Links

- part of [sandbox-mcp](../repo/shanselman--sandbox-mcp.md) (`repo:shanselman/sandbox-mcp`): method:drive-a-live-disposable-vm-through-ui-automation provenance names 'shanselman sandbox mcp'
