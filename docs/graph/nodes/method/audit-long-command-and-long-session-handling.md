# Audit long-command and long-session handling in an agent harness

Method · `method:audit-long-command-and-long-session-handling`

Check how a harness runs long shell commands (wait limits, backgrounding without re-running, timeouts, completion notice, output size, cleanup) and long conversations (result clearing, compaction, what is written to files, when to restart, memory scope).

- Also called: background jobs agent, compaction audit, long running commands agent, long session

## When to use

An agent loses constraints after compaction, re-runs long jobs, or floods context with output.

## Decide

Move a running command to the background instead of re-running; write durable state to files before compaction.

## Inputs

Harness configuration, sample long sessions.

## Method

Walk each checklist item against the harness; reproduce a long command and a compaction; note failures; fix with notifications, output caps, state files and a restart rule.

## Expected artifact

Checklist results and harness changes.

## Check

A long job completes once and is noticed; constraints survive compaction.

## Failure clue

Polling loops filling context, duplicate job runs after timeout.

## Provenance

MiniMax-AI/mcode-stack stacks/ronny/skills/{long-command-check,long-session-check}/SKILL.md

## Links

- alternative to [Keep agent session state in a file, not the conversation](file-backed-session-state-for-agent-context.md) (`method:file-backed-session-state-for-agent-context`): an audit checklist rather than a single state pattern
- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`)
