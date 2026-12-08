# Keep agent session memory on disk for resumption

Method · `method:keep-agent-session-memory-on-disk-for-resumption`

Maintain a per-session folder with state, an append-only timeline, files touched and a handoff note, checkpointing before risky steps so another agent can resume after a disconnect.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/nemo-rl-session-memory/SKILL.md
- Licence: Apache-2.0
- Also called: agent memory, handoff file, session checkpoint

## When to use

Long or experimental agent work likely to span disconnects or handoffs.

## Decide

One folder per working session; reuse it within the conversation.

## Inputs

goal, plan, current subtask, files

## Method

Create session/<timestamp>/ with session_state, timeline, files and handoff; append after major actions; checkpoint before long jobs, branch switches or user pauses; on resume read the handoff first.

## Expected artifact

session folder

## Check

A fresh agent resumes from the handoff without re-asking.

## Failure clue

State only in chat history; timeline rewritten instead of appended.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/nemo-rl-session-memory/SKILL.md

## Links

- alternative to [Advance a task list only on independent verification](advance-a-task-list-only-on-independent-verification.md) (`method:advance-a-task-list-only-on-independent-verification`): both keep agent progress in durable records
- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)

## Linked from

- [Compress agent tool activity into typed observations with an observer agent](compress-agent-tool-activity-into-typed-observations-with-an-observer-agent.md) (`method:compress-agent-tool-activity-into-typed-observations-with-an-observer-agent`) alternative to this
- [Consolidate agent memory with line-numbered evidence-cited edits](consolidate-agent-memory-with-line-numbered-evidence-cited-edits.md) (`method:consolidate-agent-memory-with-line-numbered-evidence-cited-edits`) alternative to this
