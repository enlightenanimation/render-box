# Compress agent tool activity into typed observations with an observer agent

Method · `method:compress-agent-tool-activity-into-typed-observations-with-an-observer-agent`

A second agent watches what the working agent reads, edits and runs and writes short typed observations (or an explicit skip); a session summary closes each session and the next session starts from a compact index of them.

- Source: https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/how-it-works/SKILL.md
- First published 2025-08-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/thedotmack/claude-mem)
- Also called: agent memory, claude-mem, observer agent, persistent memory across sessions, session memory
- 'agent memory' also names, in rank order: `repo:thedotmack/claude-mem`, `method:keep-agent-session-memory-on-disk-for-resumption`, `method:distill-a-working-profile-from-agent-memories`, `method:extract-and-consolidate-durable-agent-memories`, `method:ingest-sources-into-an-agent-knowledge-vault-with-snapshot-manifests`, `method:record-modding-field-notes-in-a-shared-searchable-knowledge-base`, `paper:arxiv:2408.03615`, `paper:evidence-linked-memory-llm-agents`, `project:clawvault`
- 'claude mem' also names, in rank order: `repo:thedotmack/claude-mem`
- 'session memory' also names, in rank order: `method:recall-past-agent-sessions-before-edits-debugging-and-absence-claims`

## When to use

Long or repeated agent sessions lose what earlier sessions learned and replaying raw transcripts costs too many tokens.

## Decide

Record meaning, not tool bodies: one observation per finished searchable unit, typed (bugfix, feature, refactor, change, discovery, decision), or a skip for idle and noise.

## Inputs

Hook stream of tool calls and results per session; an observer model; a local store (SQLite plus a vector index).

## Method

1) Hooks forward each tool use to a local worker. 2) The observer model answers with either a skip marker or one structured observation: a real title, 4-10 facts naming paths, a short narrative and a type; prose answers are dropped. 3) At session end it writes a summary. 4) At the next session start inject a compact index (ids, titles, types), not full records. 5) Keep the buffer bounded and never replay paused inputs after quota or auth failures.

## Expected artifact

Rows of typed observations and session summaries, searchable by id, time and text.

## Check

Start a new session and confirm the injected index names the last session's decisions; an idle session yields only skips.

## Failure clue

Observations titled after tool names, prose instead of the structured form, or the same observation stored twice after a retry.

## Provenance

https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/how-it-works/SKILL.md ; https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/claude-mem-grok-bot/skills/host-observer/SKILL.md ; https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/AGENTS.md

## Links

- alternative to [Keep agent session memory on disk for resumption](keep-agent-session-memory-on-disk-for-resumption.md) (`method:keep-agent-session-memory-on-disk-for-resumption`): observations are written by a second model and searched by index instead of a hand-kept state file
- part of [claude-mem](../repo/thedotmack--claude-mem.md) (`repo:thedotmack/claude-mem`): method:compress-agent-tool-activity-into-typed-observations-with-an-observer-agent provenance names 'thedotmack claude mem'
