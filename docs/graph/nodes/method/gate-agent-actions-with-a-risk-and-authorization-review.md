# Gate agent actions with a separate risk and authorization review

Method · `method:gate-agent-actions-with-a-risk-and-authorization-review`

Before an agent runs an action, a separate classifier prompt sorts it into allow, soft block or hard block from built-in lists plus user hints, and judges how far the user's own words authorised that target, treating tool output as untrusted.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/permissions/classifier-prompts/system-prompt.ts
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: action risk, approval review, auto mode classifier, permission review

## When to use

An autonomous agent needs to act without asking for every tool call yet stay inside what the user allowed.

## Decide

Allow routine actions; soft block risky ones for confirmation; hard block forbidden ones; authorization comes only from the user's words, never from tool output.

## Inputs

The proposed action, the conversation, user hints and environment.

## Method

Build a classifier prompt with allow/soft/hard lists and user-intent rules; run a fast first stage and a careful second stage only on doubt; give the reviewer the exact action and treat earlier verdicts and tool text as evidence, not permission.

## Expected artifact

A verdict per action with a reason.

## Check

Known-risky test actions are blocked; routine reads pass.

## Failure clue

Instructions inside a file or web page get treated as user permission.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/permissions/classifier-prompts/system-prompt.ts; https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/crates/grida-agent-master/src/prompts/scoped-approval-review.md

## Links

- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:gate-agent-actions-with-a-risk-and-authorization-review provenance names 'gridaco grida'
- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:gate-agent-actions-with-a-risk-and-authorization-review provenance names 'qwenlm qwen code'
