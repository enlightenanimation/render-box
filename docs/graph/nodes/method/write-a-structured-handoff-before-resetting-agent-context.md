# Write a structured handoff before resetting agent context

Method · `method:write-a-structured-handoff-before-resetting-agent-context`

Before compacting or handing a long agent session to a fresh instance, have the model write a fixed-section summary (goal, constraints, done/in-progress/blocked, decisions, next steps, critical context) that keeps exact paths, errors and pending questions.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/agent/src/compaction/prompts/handoff-document.md
- Also called: context compaction summary, handoff document, session summary for resume

## When to use

An agent session nears its context limit, branches, or passes work to another instance or model.

## Decide

Replace the old turns with a fixed-section handoff document rather than free prose or truncation; update an existing summary instead of rewriting it when one exists.

## Inputs

The transcript to retire, any prior summary, optional extra focus from the user.

## Method

Ask for the summary only, in fixed sections: goal, constraints and preferences, progress split into done / in progress / blocked or pending, key decisions with rationale, ordered next steps, critical context. Require exact file paths, symbol names, commands, error text and repository state; require any unanswered question to the user to be carried word for word; write next steps as imperatives to the successor; never list the handoff itself as progress.

## Expected artifact

A markdown handoff that a fresh context can continue from without the old transcript.

## Check

Resume a fresh instance from the handoff alone and see whether it repeats finished work or asks for facts the old turns held; grep the handoff for each path and error named in the last turns.

## Failure clue

Summary lists 'wrote handoff' as a step, paraphrases error messages, or drops the user's pending question, so the successor re-asks or redoes work.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/agent/src/compaction/prompts/handoff-document.md ; packages/agent/src/compaction/prompts/compaction-summary.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`)

## Linked from

- [Digest a long history serially with carry-forward blocks](digest-a-long-history-serially-with-carry-forward-blocks.md) (`method:digest-a-long-history-serially-with-carry-forward-blocks`) alternative to this
