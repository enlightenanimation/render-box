# Reproduce a reference agent's feature by diffing captured requests

Method · `method:reproduce-a-reference-agent-feature-by-diffing-captured-requests`

Run the reference coding agent and your own agent on the same scenario under a recording proxy, then compare request bodies, tool schemas, prompts and terminal output and iterate until the observable contract matches.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/agent-reproduce-feature/SKILL.md
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: agent parity, capture http traces, clone a codex feature, tool schema diff

## When to use

You want another agent CLI's feature in yours, or must show your implementation behaves like it.

## Decide

Match the observable contract that matters for the feature, not byte equality; pick one reference agent per run.

## Inputs

Reference agent binary, target repo, one written scenario, a traffic capture proxy.

## Method

Write the scenario; run the reference agent nested inside the current session with HTTP and terminal capture; extract prompts, tool definitions and outputs; implement; rerun both under the same scenario; diff requests and outputs; iterate on the differences that change behaviour.

## Expected artifact

Paired trace folders and a parity report listing remaining accepted differences.

## Check

Same scenario on both agents yields equivalent tool calls, schemas and final output.

## Failure clue

Differences only in wording are chased while a missing tool or schema field goes unnoticed.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/agent-reproduce-feature/SKILL.md; https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/agent-reproduce-align/SKILL.md

## Links

- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:reproduce-a-reference-agent-feature-by-diffing-captured-requests provenance names 'qwenlm qwen code'
