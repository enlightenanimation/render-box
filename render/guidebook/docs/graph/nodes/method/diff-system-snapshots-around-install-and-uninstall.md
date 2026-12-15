# Diff system snapshots around install and uninstall

Method · `method:diff-system-snapshots-around-install-and-uninstall`

Test an installer in a fresh VM by snapshotting, installing silently, snapshotting, optionally testing, uninstalling and snapshotting again to show what was added and left behind.

- Source: https://github.com/shanselman/sandbox-mcp/blob/57db757610cc9bd937786c8db608868a92d09d68/skills/windows-sandbox-installer-test/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/shanselman/sandbox-mcp)
- Also called: installer test, silent install switches, uninstall leftovers

## When to use

Checking that an installer installs silently and its uninstaller cleans up.

## Decide

Pass the right silent switch for the installer family; use the registered uninstall entry.

## Inputs

An msi, exe or script installer; its silent switch.

## Method

Boot a clean sandbox; snapshot; install with /qn (msi) or the family switch (/S, /VERYSILENT, --silent); snapshot; run optional test; uninstall via product code or quiet uninstall string; snapshot; diff the three.

## Expected artifact

A diff of files, registry and services added and left behind.

## Check

After uninstall the diff against the first snapshot is empty except expected logs.

## Failure clue

Installer hangs on a dialog until timeout because no silent switch was given.

## Provenance

skills/windows-sandbox-installer-test/SKILL.md, shanselman/sandbox-mcp@57db7576

## Links

- part of [sandbox-mcp](../repo/shanselman--sandbox-mcp.md) (`repo:shanselman/sandbox-mcp`): method:diff-system-snapshots-around-install-and-uninstall provenance names 'shanselman sandbox mcp'
