# Detonate untrusted files in a networkless disposable VM

Method · `method:detonate-untrusted-files-in-a-networkless-disposable-vm`

Run a suspect file as a double-click would, with auditing on and no network adapter, record processes, persistence and lookups, then destroy the machine.

- Source: https://github.com/shanselman/sandbox-mcp/blob/57db757610cc9bd937786c8db608868a92d09d68/skills/windows-sandbox-detonate/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/shanselman/sandbox-mcp)
- Also called: detonate file, malware sandbox, what does this exe do

## When to use

Someone asks what an untrusted exe, script or attachment does.

## Decide

Start with network off; raise to firewall or on only with the user explicit acceptance of the risk.

## Inputs

The suspect file, optional arguments, watch duration.

## Method

Launch in a fresh sandbox with auditing; watch up to the duration or until spawned processes exit; record process tree, persistence writes, DNS lookups (and blocked connections in firewall mode); destroy the sandbox.

## Expected artifact

A behaviour report.

## Check

Report lists every spawned process and persistence change; no host execution occurred.

## Failure clue

File that waits before acting looks benign unless a full-duration run is used.

## Provenance

skills/windows-sandbox-detonate/SKILL.md, shanselman/sandbox-mcp@57db7576

## Links

- part of [sandbox-mcp](../repo/shanselman--sandbox-mcp.md) (`repo:shanselman/sandbox-mcp`): method:detonate-untrusted-files-in-a-networkless-disposable-vm provenance names 'shanselman sandbox mcp'
