# Extract and consolidate durable agent memories

Method · `method:extract-and-consolidate-durable-agent-memories`

Turn finished sessions into long-term memory in two passes: a strict-JSON extractor keeps only durable decisions, pitfalls and workflows (or returns empty), and a later consolidator merges them into a bank that is recalled as background, not instructions.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/memories/stage_one_system.md
- Also called: agent memory, long-term memory, memory consolidation

## When to use

An agent harness should remember project conventions and resolved failures across sessions.

## Decide

Extract per session, consolidate in a separate pass, and inject recalled memories as untrusted background.

## Inputs

Session transcript or single user prompt; existing memory bank.

## Method

Stage one: a model returns JSON with a short summary, a slug and detailed memory blocks, or empty fields when nothing durable happened; a variant records only decisions the human made (architecture, product, style, constraint). Stage two consolidates the queue into the bank, dropping duplicates and stale items. At recall, a relevance judge picks entries and the system prompt marks them as possibly stale background.

## Expected artifact

A memory bank of durable decisions and lessons, plus per-session rollout summaries.

## Check

Check that most sessions yield empty extractions and that recalled memories match the current task.

## Failure clue

Transient chatter stored as memory, or recalled memory obeyed as if it were the user's instruction.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/memories/stage_one_system.md ; memories/sharpshooter-extract-system.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`)

## Linked from

- [Derive a personal skill from the user's own history](derive-a-personal-skill-from-the-users-own-history.md) (`method:derive-a-personal-skill-from-the-users-own-history`) alternative to this
