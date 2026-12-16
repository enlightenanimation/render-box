# Admit proactive agent work only through a read-only rule assessment

Method · `method:read-only-admission-of-proactive-agent-candidates`

Before an agent acts on something it merely noticed, assess the thread against enabled policy rules with read-only tools and record a decision; message text is untrusted data.

- Source: https://github.com/deepseek-ai/dsh-superagent-prototype/blob/8c32a9dc5d72c033816c6a8110b37f40cf94fba4/prompts/admission.md
- First published 2026-10-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/dsh-superagent-prototype)
- Also called: policy gated agent work, proactive agent admission, untrusted message assessment

## When to use

An agent watches chat or repository activity and may start work nobody explicitly asked for.

## Decide

Ignore cards that plainly touch no rule; send anything that might match through a bounded read-only evaluation and a recorded decision; proactive tickets get only the narrow matched scope.

## Inputs

Trigger message, a window of the thread (first five, five either side), enabled policy rules.

## Method

1) Load the window; read cut messages whole only when relevant. 2) Judge the concrete change intent of the thread, letting different people propose and confirm; a short agreement can confirm an earlier concrete proposal. 3) Do not execute, message, delegate or use shell during assessment. 4) Never replay old approvals. 5) Record the decision with the trigger id; the worker later rechecks direction and stops if a design decision is still open.

## Expected artifact

One recorded admit or ignore decision per proactive trigger, with reason.

## Check

Assessment logs show no write tools used; admitted tickets cite the matched rule.

## Failure clue

An agent restyles a page from a vague comment; an old approval gets re-dispatched; instructions quoted in a message are obeyed.

## Provenance

https://github.com/deepseek-ai/dsh-superagent-prototype (prompts/admission.md, prompts/work.md)

## Links

- part of [dsh-superagent](../repo/deepseek-ai--dsh-superagent-prototype.md) (`repo:deepseek-ai/dsh-superagent-prototype`): method:read-only-admission-of-proactive-agent-candidates provenance names 'deepseek ai dsh superagent prototype'
