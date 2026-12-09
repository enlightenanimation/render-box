# Keep agent session state in a file, not the conversation

Method · `method:file-backed-session-state-for-agent-context`

Maintain an active session-state file with a checkpoint and narrative; hooks restore it at session start and before compaction, and a rotate step moves old narrative into a log so the live file stays short.

- Also called: context management, pre-compact hook, session state file

## When to use

Long agent sessions lose decisions when context is compacted or a new session starts.

## Decide

The file is the memory; the conversation is disposable.

## Inputs

Session-state template, start/stop/pre-compact hooks.

## Method

1. Write decisions and the next step to the state file as they happen. 2. On session start, print the recovery block from it. 3. Before compaction, save the checkpoint. 4. Rotate narrative into a dated log.

## Expected artifact

production/session-state/active.md plus session logs.

## Check

Start a fresh session: the agent states the current task and next step from the file alone.

## Failure clue

Recovery block empty: the hook ran from a directory that is not the project root.

## Provenance

donchitos/claude-code-game-studios .claude/docs/context-management.md, templates/session-state.md, hooks/session-start.sh

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`)

## Linked from

- [Audit long-command and long-session handling in an agent harness](audit-long-command-and-long-session-handling.md) (`method:audit-long-command-and-long-session-handling`) alternative to this
- [Consolidate agent memory in a scheduled dream pass](consolidate-agent-memory-in-a-scheduled-dream-pass.md) (`method:consolidate-agent-memory-in-a-scheduled-dream-pass`) alternative to this
