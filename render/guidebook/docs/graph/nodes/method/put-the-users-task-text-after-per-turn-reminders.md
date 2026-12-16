# Put the user's task text after per-turn reminders

Method · `method:put-the-users-task-text-after-per-turn-reminders`

When a turn's user message is assembled from reminders, attachments and the typed request, place the typed request last and intact so the model does not mistake a reminder for the whole message.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/docs/design/2026-11-04-prompt-context-placement.md
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: prompt context placement, system reminder ordering, user task lost

## When to use

A model answers as if no task was given although the request reached the provider.

## Decide

Reminders and attachments first, the person's own text last and unsplit.

## Inputs

Turn assembly code, a failing transcript.

## Method

List every source that contributes parts to the user entry; fix their order so the typed request is the final part; add a test that a long numbered request survives assembly verbatim and in last position.

## Expected artifact

A fixed assembly order and a regression test.

## Check

The model acts on a long multi-step request in the same turn.

## Failure clue

Model replies that it has not received a task.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/docs/design/2026-11-04-prompt-context-placement.md

## Links

- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:put-the-users-task-text-after-per-turn-reminders provenance names 'qwenlm qwen code'
