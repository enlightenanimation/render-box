# Record modding field notes in a shared searchable knowledge base

Method · `method:record-modding-field-notes-in-a-shared-searchable-knowledge-base`

Search a shared base of field notes before starting on a game, and afterwards contribute a note with exact versions, route, engine facts, verification and gotchas.

- Source: https://github.com/rehan-remade/universal-modder/blob/a34eae75732d7fd5e7810abde188063e72829525/.agents/skills/share-field-notes/SKILL.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/rehan-remade/universal-modder)
- Also called: agent memory, field notes, modding notes, shared knowledge base
- 'agent memory' also names, in rank order: `repo:thedotmack/claude-mem`, `method:keep-agent-session-memory-on-disk-for-resumption`, `method:compress-agent-tool-activity-into-typed-observations-with-an-observer-agent`, `method:distill-a-working-profile-from-agent-memories`, `method:extract-and-consolidate-durable-agent-memories`, `method:ingest-sources-into-an-agent-knowledge-vault-with-snapshot-manifests`, `paper:arxiv:2408.03615`, `paper:evidence-linked-memory-llm-agents`, `project:clawvault`

## When to use

Agents repeatedly mod the same games and lose what earlier runs learnt.

## Decide

Write notes with exact versions and how each fact was verified; search before work.

## Inputs

Finished project facts.

## Method

Search notes by game and engine; reuse the route; after finishing, write a note (versions, route, steps, checks, traps) and submit it to the shared base with tests that the search finds it.

## Expected artifact

One field note per project.

## Check

Search for the game returns the new note.

## Failure clue

Notes without versions; unverifiable claims.

## Provenance

rehan-remade/universal-modder .agents/skills/share-field-notes/SKILL.md

## Links

- part of [universal-modder](../repo/rehan-remade--universal-modder.md) (`repo:rehan-remade/universal-modder`): method:record-modding-field-notes-in-a-shared-searchable-knowledge-base provenance names 'rehan remade universal modder'
