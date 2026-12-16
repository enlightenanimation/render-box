# Delegate long work to another agent session and read its answer

Method · `method:delegate-long-work-to-another-agent-session-and-read-its-answer`

Start a separate watched agent session for work that can run beside yours, needs another vendor's view, takes long or needs its own folder; wait, read its answer, close it; do quick work yourself.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/hachi/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: agent delegation, harness goal, multi-agent, second opinion
- 'agent delegation' also names, in rank order: `method:delegate-to-a-paid-agent-on-evidence-with-a-spend-cap-and-idempotency-key`
- 'multi agent' also names, in rank order: `method:delegate-to-a-paid-agent-on-evidence-with-a-spend-cap-and-idempotency-key`

## When to use

A task splits into parts that run in parallel or need another model.

## Decide

Delegate only long, parallel or second-opinion work; ask before starting when repo, machine or agent is unclear.

## Inputs

Goal, target machine and folder, agent engine.

## Method

Open a goal; start a session with a clear brief; wait on it; read its final answer; close it; integrate.

## Expected artifact

Session answer and the integrated result.

## Check

Each delegated session has a read answer and was closed.

## Failure clue

Sessions left running, briefs missing the folder.

## Provenance

github.com/autonomous-ai/openharness plugins/harness/skills/harness

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:delegate-long-work-to-another-agent-session-and-read-its-answer provenance names 'autonomous ai openharness'
