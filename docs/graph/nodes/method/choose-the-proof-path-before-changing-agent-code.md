# Choose the proof path before changing agent code

Method · `method:choose-the-proof-path-before-changing-agent-code`

When an agent, model provider or tool surface misbehaves, first pick the logs, probes and stored transcripts that will prove the cause, then change code.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/AGENTS.md
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: agent debugging, evidence first

## When to use

A tool call, stream or model response behaves wrongly in a live agent.

## Decide

Decide what evidence would confirm the cause and fetch it before editing.

## Inputs

Session id, stored transcripts and attachments, logs, provider probe.

## Method

Reproduce with the smallest probe; pull the stored session transcript and tool payloads; compare against expected tool surface; state the hypothesis with the evidence; fix; re-run the same probe as proof.

## Expected artifact

A fix accompanied by before/after evidence from the same probe.

## Check

The same probe fails before and passes after.

## Failure clue

Code changed on a guess; proof gathered from a different path than the failure.

## Provenance

repo:openclaw/openclaw .agents/skills/openclaw-debugging/SKILL.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:choose-the-proof-path-before-changing-agent-code provenance names 'openclaw openclaw'
