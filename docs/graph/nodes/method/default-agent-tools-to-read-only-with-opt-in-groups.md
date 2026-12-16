# Default agent tools to read-only with opt-in groups

Method · `method:default-agent-tools-to-read-only-with-opt-in-groups`

Expose an agent tool surface read-only by default; group risky tools (payments, writes) behind explicit opt-in, confirmation flags and preview variants, all enforced from one policy table.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/docs/prompts/03-mcp-tool-policy-skill.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: mcp tool policy, read-only default tools

## When to use

Publishing an MCP server or agent tool set with actions that spend or change state.

## Decide

One table defines groups, tiers, confirm flags and bound arguments for every server.

## Inputs

Tool inventory with side effects.

## Method

Classify each tool by tier; enable read-only tools by default; require an enablement grammar for risky groups; add preview tools that show effects without acting; bind dangerous arguments; ship one model-facing skill document describing the policy.

## Expected artifact

Policy module plus a skill doc.

## Check

Call a risky tool without opt-in and expect refusal; call its preview and expect no side effect.

## Failure clue

Agents spend money or write data from a default install.

## Provenance

repo:nirholas/three.ws docs/prompts/03-mcp-tool-policy-skill.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:default-agent-tools-to-read-only-with-opt-in-groups provenance names 'nirholas three ws'
