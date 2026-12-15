# Smoke-test a build on a throwaway clean Windows VM

Method · `method:smoke-test-a-build-on-a-throwaway-clean-windows-vm`

Check an app runs on a fresh machine: static dependency scan first, then one-shot run in a disposable Windows Sandbox with screenshot, crash log check and optional test script.

- Source: https://github.com/shanselman/sandbox-mcp/blob/57db757610cc9bd937786c8db608868a92d09d68/skills/windows-sandbox-app-test/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/shanselman/sandbox-mcp)
- Also called: clean machine test, windows sandbox smoke test, works on my machine

## When to use

A build must run without the developer machine installed runtimes.

## Decide

Diagnose dependencies statically before booting; treat the sandbox as a new customer PC.

## Inputs

The exe, folder or MSIX; optional test script.

## Method

Run the dependency scan and report its limits; boot a disposable sandbox, copy in and launch; capture a screenshot, process state and crash or .NET exception logs; run the test script; destroy the VM and keep the report.

## Expected artifact

A report with deps, screenshot and pass/fail.

## Check

App still running after launch window, no crash events, test script exit 0.

## Failure clue

Passing on the dev box but missing a VC++ or .NET runtime on clean machines.

## Provenance

skills/windows-sandbox-app-test/SKILL.md, shanselman/sandbox-mcp@57db7576

## Links

- part of [sandbox-mcp](../repo/shanselman--sandbox-mcp.md) (`repo:shanselman/sandbox-mcp`): method:smoke-test-a-build-on-a-throwaway-clean-windows-vm provenance names 'shanselman sandbox mcp'
