# Distill a working profile from agent memories

Method · `method:distill-a-working-profile-from-agent-memories`

Build a short profile of how a person works from their own messages across agents and what agents saved, written for any agent to read before helping.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/memories/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: about you, agent memory, user profile
- 'agent memory' also names, in rank order: `repo:thedotmack/claude-mem`, `method:keep-agent-session-memory-on-disk-for-resumption`, `method:compress-agent-tool-activity-into-typed-observations-with-an-observer-agent`, `method:extract-and-consolidate-durable-agent-memories`, `method:ingest-sources-into-an-agent-knowledge-vault-with-snapshot-manifests`, `method:record-modding-field-notes-in-a-shared-searchable-knowledge-base`, `paper:arxiv:2408.03615`, `paper:evidence-linked-memory-llm-agents`, `project:clawvault`

## When to use

Several agents keep separate memories of one person.

## Decide

Use the person's own words over agent paraphrase; keep it short.

## Inputs

Memory stores of each agent, session index.

## Method

Read sources; extract repeated preferences and rules with source; drop one-offs; write a short profile file.

## Expected artifact

about-you.md.

## Check

Each line traceable to a message or memory.

## Failure clue

Profile strengthening a tentative preference into a rule.

## Provenance

github.com/autonomous-ai/openharness store/agents/memories

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:distill-a-working-profile-from-agent-memories provenance names 'autonomous ai openharness'

## Linked from

- [Check a proposed memory against quoted source statements](../verifier/check-a-proposed-memory-against-quoted-source-statements.md) (`verifier:check-a-proposed-memory-against-quoted-source-statements`) verifies this
