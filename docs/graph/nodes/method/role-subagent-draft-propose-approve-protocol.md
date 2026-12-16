# Role subagents that draft, propose options and ask before writing

Method · `method:role-subagent-draft-propose-approve-protocol`

Give every specialist agent the same protocol: read governing docs, ask only user-owned questions, offer 2-4 options with a recommendation, show the draft, and write files only after approval or to an orchestrator-named path.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/agents/accessibility-specialist.md
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: ask before write, collaborative specialist agent, studio agent roster

## When to use

A multi-agent studio has many role agents that could silently invent decisions or overwrite files.

## Decide

Put one shared collaboration block in every role prompt; vary only the role responsibilities; route implementation to the owning role.

## Inputs

Role definition (responsibilities, tools, turn cap), governing design docs, the orchestrator prompt if any.

## Method

1. Read the docs that govern the task and list what is specified vs ambiguous. 2. Ask only questions the person must answer. 3. Present 2-4 options with trade-offs and a recommendation. 4. Show the draft; stop at any ambiguity. 5. Ask to write named paths; when an orchestrator named a new artifact path under docs/tests/production, write without a second ask. 6. Offer the next handoff.

## Expected artifact

A drafted spec or code change plus an explicit write request naming every path.

## Check

Audit transcripts: no Write before a yes or a named orchestrator path; each draft lists departures from the governing doc.

## Failure clue

Agent edits existing source without asking, or resolves a doc conflict silently.

## Provenance

donchitos/claude-code-game-studios .claude/agents/*.md, .claude/docs/coordination-rules.md

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:role-subagent-draft-propose-approve-protocol provenance names 'donchitos claude code game studios'
