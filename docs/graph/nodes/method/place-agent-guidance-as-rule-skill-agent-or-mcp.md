# Place agent guidance as rule, skill, agent or MCP

Method · `method:place-agent-guidance-as-rule-skill-agent-or-mcp`

Before adding agent configuration, decide whether it is always-on guidance, an on-demand skill, a subagent or a tool server, and check for overlap and context cost.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/.claude/agents/config-auditor.md
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: agent config audit, skill vs rule

## When to use

Someone wants to add a rule, skill, agent or MCP to a repository.

## Decide

Always-on files hold only rules every task needs; procedures go in skills; isolated work in agents; external actions in MCP.

## Inputs

Existing AGENTS.md, skills, agents, MCP list.

## Method

Read existing config; classify the new item; search for duplicates; estimate context load; recommend placement or merge.

## Expected artifact

A placement decision with any duplicate named.

## Check

Always-on files stay small; no two skills cover the same trigger.

## Failure clue

Growing always-on files; overlapping skills; idle MCP servers eating context.

## Provenance

comet-ml/opik @a9184e21 .claude/agents/config-auditor.md

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:place-agent-guidance-as-rule-skill-agent-or-mcp provenance names 'comet ml opik'
