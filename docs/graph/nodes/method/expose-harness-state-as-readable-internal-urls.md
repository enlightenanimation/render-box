# Expose harness state as readable internal URLs

Method · `method:expose-harness-state-as-readable-internal-urls`

Give the agent URL schemes (agent, memory, session, history, issue, process, rule, skill, config) that its ordinary read tool can open, so harness state is inspected with one tool instead of many bespoke ones.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/internal-urls/router.ts
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: agent:// urls, internal urls

## When to use

An agent needs to read subagent output, memories, past sessions, issues or process logs.

## Decide

Map each state store to a URL scheme served through the read tool.

## Inputs

The harness's state stores and a read tool that accepts URLs.

## Method

Define one scheme per store with a short reference page describing paths and selectors; the read tool resolves them; large outputs are paged.

## Expected artifact

Uniform read access to harness state.

## Check

Read each scheme's sample URL and confirm the content matches the store.

## Failure clue

Schemes that write or mutate state through read, or unbounded outputs.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/internal-urls/

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:expose-harness-state-as-readable-internal-urls provenance names 'can1357 oh my pi'
