# Write self-contained agent work orders

Method · `method:write-self-contained-agent-work-orders`

Write each task as one file a fresh agent can run: re-derive state first, list files in scope, tasks, checkable done lines and blocker resolutions; rank files by name; audit claimed status against code.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/README.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: agent task brief, work order prompt

## When to use

Many parallel coding agents work through a backlog.

## Decide

Each order carries every fact it needs and never trusts its own status text.

## Inputs

Backlog item, repository facts, commands.

## Method

Start with a Step 0 of commands that re-derive state; name files in scope; number tasks; write definition-of-done lines that a reader can verify; add a never-blocked table; prefix filenames with rank; archive only when every line is verified; periodically audit orders against code, tests and production with several agents.

## Expected artifact

Folder of ranked, runnable work orders plus an audit report.

## Check

An auditor agent checks each done line against files, routes and tests, not the status section.

## Failure clue

Orders marked done that are not live, or agents asking questions because context was missing.

## Provenance

repo:nirholas/three.ws prompts/README.md; prompts/RUN-ORDER.md; docs/ops/prompts-audit-2026-11-04.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:write-self-contained-agent-work-orders provenance names 'nirholas three ws'
