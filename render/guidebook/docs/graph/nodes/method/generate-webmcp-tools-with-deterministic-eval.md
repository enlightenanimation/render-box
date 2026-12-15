# Expose a page workflow as WebMCP tools and prove them against the UI

Method · `method:generate-webmcp-tools-with-deterministic-eval`

Write a manifest of goal, required state, tools, expected calls and UI changes; implement the tools as an init script; load it before navigation; invoke them and check the page reaches the same success signal as the manual UI path.

- Source: https://github.com/vercel-labs/agent-browser/blob/a542c248bd03f90d1b40062ebd93b022c5eb896b/skill-data/webmcp-gen/SKILL.md
- First published 2026-01-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/vercel-labs/agent-browser)
- Also called: agent-ready site, page tools, webmcp

## When to use

A site workflow should be callable by agents as tools instead of through clicking.

## Decide

Prefer declarative tools for semantic forms; mark consequential actions for confirmation.

## Inputs

Target page, workflow, success and failure signals.

## Method

1. Define goal and allowed actions. 2. Explore the UI and record signals. 3. Write manifest, init script and eval cases. 4. Load the script, list and invoke tools. 5. Compare results with the UI path and write a report.

## Expected artifact

manifest.json, webmcp.init.js, eval.json, eval report.

## Check

Every eval case reaches its expected UI change.

## Failure clue

Tool succeeds but page state differs: the tool bypassed the UI’s own validation.

## Provenance

vercel-labs/agent-browser skill-data/webmcp-gen/SKILL.md

## Links

- part of [agent-browser](../repo/vercel-labs--agent-browser.md) (`repo:vercel-labs/agent-browser`): method:generate-webmcp-tools-with-deterministic-eval provenance names 'vercel labs agent browser'
