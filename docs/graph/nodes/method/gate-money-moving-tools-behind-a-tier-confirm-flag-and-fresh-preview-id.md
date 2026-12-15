# Gate money-moving agent tools behind a tier, a confirm flag and a fresh preview id

Method · `method:gate-money-moving-tools-behind-a-tier-confirm-flag-and-fresh-preview-id`

Tier tools as read, write or financial; financial tools stay hidden by default and each call needs a confirm flag plus a preview id issued within ten minutes for the same arguments.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/mcp-policy/plugins/mcp-policy/skills/apply-mcp-policy/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: human approval, mcp safety, preview confirm execute, tool policy

## When to use

Building or auditing an agent tool server where some tools spend money or act irreversibly.

## Decide

Read and write on by default, financial off; resolve enabled tools from an explicit list, then a spec string, then saved selection, then default.

## Inputs

Tool catalogue with groups and tiers.

## Method

Apply the policy before registering tools; add the confirm and preview arguments to financial tools; reject calls with stale or mismatched preview ids; read before writing; report receipts.

## Expected artifact

A tool server where irreversible calls require a fresh preview and explicit confirmation.

## Check

A financial call without a fresh matching preview id is refused.

## Failure clue

Agents chaining preview and execute without user confirmation show as confirm flags set by the model alone.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/mcp-policy/plugins/mcp-policy/skills/apply-mcp-policy/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:gate-money-moving-tools-behind-a-tier-confirm-flag-and-fresh-preview-id provenance names 'nirholas three ws'
