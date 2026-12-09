# Distill a working profile from agent memories

Method · `method:distill-a-working-profile-from-agent-memories`

Build a short profile of how a person works from their own messages across agents and what agents saved, written for any agent to read before helping.

- Also called: about you, agent memory, user profile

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

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)

## Linked from

- [Check a proposed memory against quoted source statements](../verifier/check-a-proposed-memory-against-quoted-source-statements.md) (`verifier:check-a-proposed-memory-against-quoted-source-statements`) verifies this
