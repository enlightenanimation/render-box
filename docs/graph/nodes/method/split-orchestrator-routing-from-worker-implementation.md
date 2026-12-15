# Split request routing from implementation in a multi-agent coding team

Method · `method:split-orchestrator-routing-from-worker-implementation`

An orchestrator only routes chat and issue requests to tickets (accept, attach, stop, ignore); workers own investigation, choices and verification; routing never rewrites the request.

- Source: https://github.com/deepseek-ai/dsh-superagent-prototype/blob/8c32a9dc5d72c033816c6a8110b37f40cf94fba4/prompts/dispatch.md
- First published 2026-10-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/dsh-superagent-prototype)
- Also called: accept attach stop ignore, orchestrator worker split, ticket routing agent

## When to use

Several coding agents serve one repository from chat and GitHub threads and requests keep getting merged, lost or over-specified by the router.

## Decide

Route each candidate once by its trigger id into accept, attach, stop or ignore; attach only on an explicit pointer to that ticket; similar subject means new work; workers derive requirements from the original source.

## Inputs

Candidate cards (source refs, thread tickets, referenced tickets, sender strength); ticket list; thread subscriptions.

## Method

1) Orchestrator reads summaries only, never code or logs outside assessment. 2) For each candidate choose accept (title, worktree, short acknowledgement naming the change), attach (only if the message quotes or links the ticket's PR, issue, source or acknowledgement, or exactly one ticket fits 'the change just made'), stop (explicit human stop only) or ignore (with reason). 3) Accepting subscribes the thread; later messages on it reach the ticket's worker, who keeps or hands back each. 4) Worker reports, follow-ups and job ends arrive as messages: never poll or sleep. 5) Never merge, close issues or leak private chat to GitHub.

## Expected artifact

A ticket per distinct request with its thread subscriptions and a worker carrying the change to a PR.

## Check

Every candidate has exactly one recorded disposition; no ticket carries router-added requirements; handed-back messages are never re-attached to the same ticket.

## Failure clue

Wrong attachments subscribe a ticket to an unrelated thread; router-written acceptance criteria drift from the person's words; agents waiting with sleep loops.

## Provenance

https://github.com/deepseek-ai/dsh-superagent-prototype (prompts/orchestrator.md, shared.md, dispatch.md, subscriptions.md, worker.md)

## Links

- part of [dsh-superagent](../repo/deepseek-ai--dsh-superagent-prototype.md) (`repo:deepseek-ai/dsh-superagent-prototype`): method:split-orchestrator-routing-from-worker-implementation provenance names 'deepseek ai dsh superagent prototype'
