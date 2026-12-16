# Curate durable session facts at session end

Method · `method:curate-durable-session-facts-at-session-end`

At the end of a session, list what was decided, which commands broke and what repaired them, keep only durable non-obvious facts, confirm them with the user, and store each as one self-contained line.

- Source: https://github.com/vshulcz/deja-vu/blob/e4479947938f31600795ab99b3d33c1282ecef0f/claude-plugin/skills/deja-reflect/SKILL.md
- First published 2026-07-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/vshulcz/deja-vu)
- Also called: end of session memory, memory curation, reflect, remember decisions

## When to use

A working session ends with decisions or gotchas the next session would otherwise rediscover.

## Decide

Keep invariants, non-obvious flags, rejected approaches with reasons, stated rules; skip what the code already shows and one-off typos.

## Inputs

The session's decisions and failures; existing stored notes.

## Method

Read existing notes and recurring frictions to avoid duplicates; distil 1-3 one-line facts; show them to the user; store each confirmed fact.

## Expected artifact

1-3 stored, self-contained facts.

## Check

The next session's recall returns them for the relevant terms; no duplicates.

## Failure clue

Memory filled with transient debugging steps, facts stored without confirmation.

## Provenance

vshulcz/deja-vu skills/deja-reflect/SKILL.md, claude-plugin/skills/deja-reflect/SKILL.md

## Links

- part of [deja](../repo/vshulcz--deja-vu.md) (`repo:vshulcz/deja-vu`): method:curate-durable-session-facts-at-session-end provenance names 'vshulcz deja vu'
- uses [Recall past agent sessions before edits, debugging and claims of absence](recall-past-agent-sessions-before-edits-debugging-and-absence-claims.md) (`method:recall-past-agent-sessions-before-edits-debugging-and-absence-claims`): method:curate-durable-session-facts-at-session-end provenance names 'deja vu'
