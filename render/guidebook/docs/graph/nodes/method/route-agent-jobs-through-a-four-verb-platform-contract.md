# Route agent jobs through a four-verb platform contract

Method · `method:route-agent-jobs-through-a-four-verb-platform-contract`

An agent drives training or render jobs on Docker, Kubernetes, Slurm, a cloud box or a virtualenv through one submit/status/logs/cancel contract over each native CLI, recording every run in a job record.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/plugins/nvidia-tao-toolkit/AGENTS.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: TAO Claw agent, job record, platform-neutral job contract, submit status logs cancel

## When to use

An agent must launch long GPU jobs on whichever compute platform the user has, without an SDK in between.

## Decide

Resolve the model or workload first (model-first routing), then pick the platform skill; keep the four verbs identical across platforms.

## Inputs

Model id or task description, platform choice, data location, secrets kept out of logs.

## Method

Resolve the requested model to its metadata and backend contract; choose the workflow; build the job spec; submit through the platform skill; poll status, tail logs, cancel on request; write each run to a job record with secrets redacted.

## Expected artifact

A job record per run with platform, spec, state transitions and log location.

## Check

status returns a terminal state and the job record matches the platform's own view; logs contain no secrets.

## Failure clue

Routing by generic workflow before resolving the model picks the wrong image or spec.

## Provenance

NVIDIA/skills plugins/nvidia-tao-toolkit/AGENTS.md @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:route-agent-jobs-through-a-four-verb-platform-contract provenance names 'nvidia skills'
