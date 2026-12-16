# Keep agent session memory on disk for resumption

Method · `method:keep-agent-session-memory-on-disk-for-resumption`

Maintain a per-session folder with state, an append-only timeline, files touched and a handoff note, checkpointing before risky steps so another agent can resume after a disconnect.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/nemo-rl-session-memory/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: agent memory, handoff file, session checkpoint
- 'agent memory' also names, in rank order: `repo:thedotmack/claude-mem`, `method:compress-agent-tool-activity-into-typed-observations-with-an-observer-agent`, `method:distill-a-working-profile-from-agent-memories`, `method:extract-and-consolidate-durable-agent-memories`, `method:ingest-sources-into-an-agent-knowledge-vault-with-snapshot-manifests`, `method:record-modding-field-notes-in-a-shared-searchable-knowledge-base`, `paper:arxiv:2408.03615`, `paper:evidence-linked-memory-llm-agents`, `project:clawvault`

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

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:keep-agent-session-memory-on-disk-for-resumption provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0

## Linked from

- [Compress agent tool activity into typed observations with an observer agent](compress-agent-tool-activity-into-typed-observations-with-an-observer-agent.md) (`method:compress-agent-tool-activity-into-typed-observations-with-an-observer-agent`) alternative to this
