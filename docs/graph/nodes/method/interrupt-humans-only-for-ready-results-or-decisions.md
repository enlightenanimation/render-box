# Message people only for a ready result, a needed decision or a definite failure

Method · `method:interrupt-humans-only-for-ready-results-or-decisions`

Agents keep progress internal and send an unsolicited message only for a validated deliverable, one structured question the owner must answer, or a definite inability; the question goes where the asker wrote.

- Source: https://github.com/deepseek-ai/dsh-superagent-prototype/blob/8c32a9dc5d72c033816c6a8110b37f40cf94fba4/prompts/team/communication.md
- First published 2026-10-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/dsh-superagent-prototype)
- Also called: agent human attention rule, no progress spam, structured human question

## When to use

Autonomous agents work on requests from chat and their progress chatter is drowning the people who asked.

## Decide

Unsolicited message only when human attention is required; a blocked label or an existing PR is not a milestone; questions are structured requests copied exactly, raised where the person wrote.

## Inputs

Ticket state, worker report with optional human_action question, source thread.

## Method

1) Acknowledge each human request once, naming the object and intended result. 2) Keep progress, drafts, retries and pending checks internal. 3) When the owner must decide, the worker files one concrete question (human_action) tied to the trigger; the orchestrator copies it exactly and asks in the original thread. 4) Clear a resolved question explicitly. 5) Deliver the ready result and real PR link in the source thread; a queued reply is not delivery and a dropped one is not resent elsewhere.

## Expected artifact

Short acknowledgement, at most one open question per ticket, and a final ready-result message in the source thread.

## Check

Count unsolicited messages per ticket: each maps to ack, question, ready result or definite failure.

## Failure clue

Messages saying 'PR opened, still working', invented questions from progress, the same question asked twice, results posted only on GitHub.

## Provenance

https://github.com/deepseek-ai/dsh-superagent-prototype (prompts/team/communication.md, replies.md, handoff*.md)

## Links

- part of [dsh-superagent](../repo/deepseek-ai--dsh-superagent-prototype.md) (`repo:deepseek-ai/dsh-superagent-prototype`): method:interrupt-humans-only-for-ready-results-or-decisions provenance names 'deepseek ai dsh superagent prototype'
