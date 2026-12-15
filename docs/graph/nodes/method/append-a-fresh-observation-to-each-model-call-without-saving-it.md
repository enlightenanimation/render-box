# Append a fresh observation to each model call without saving it

Method · `method:append-a-fresh-observation-to-each-model-call-without-saving-it`

In an embodied agent loop, build the world observation (visible blocks, entities, inventory, health, unread messages, recent hits, optional image) just before each model request and attach it to that request only, so the transcript does not fill with stale state.

- Source: https://github.com/yc-software/minecraft-agent-harness/blob/775d558689f5e4eaa0f1d0d7a320035190b1fce6/docs/architecture.md
- First published 2026-10-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/yc-software/minecraft-agent-harness)
- Also called: Minecraft agent harness, embodied agent loop, observation injection
- 'minecraft agent harness' also names, in rank order: `repo:yc-software/minecraft-agent-harness`

## When to use

An agent acts in a changing world over long sessions.

## Decide

Observation is transient context, not history; the model acts only through tools; events are queued, coalesced and urgent ones interrupt.

## Inputs

A world connection and a model session with a context-transform hook.

## Method

Hook the outgoing request; compute the current observation; append it; on reply run tool calls; idle after a final answer and wake on timer or event; back off on model errors.

## Expected artifact

A long-running agent whose context holds actions and results, with only one current observation.

## Check

Transcript size grows with actions only; observation in each request matches the live state.

## Failure clue

Agent acting on outdated inventory or positions copied from old turns.

## Provenance

minecraft-agent-harness docs/architecture.md

## Links

- part of [minecraft-agent-harness](../repo/yc-software--minecraft-agent-harness.md) (`repo:yc-software/minecraft-agent-harness`): method:append-a-fresh-observation-to-each-model-call-without-saving-it provenance names 'minecraft agent harness'
- uses [Mineflayer](../repo/prismarinejs--mineflayer.md) (`repo:prismarinejs/mineflayer`): read in yc-software/minecraft-agent-harness at 775d558689f5: docs/architecture.md names 'mineflayer'
