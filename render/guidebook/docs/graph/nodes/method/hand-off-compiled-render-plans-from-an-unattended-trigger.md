# Hand off compiled render plans from an unattended trigger

Method · `method:hand-off-compiled-render-plans-from-an-unattended-trigger`

When a scheduler triggers a synthetic-data render with nobody to ask, compile the job to a serialized plan, apply and name documented defaults, and return it for the orchestrator to execute, one process per render.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/cdf-simulation/evals/evals.json
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: Airflow render hand-off, compile_orders, independent launch, no clarifying question

## When to use

An Airflow-style DAG asks an agent to generate synthetic images from a USD board or scene with no human available.

## Decide

Do not ask questions and do not render inside the agent: compile, serialize and hand off; split variants into independent launches.

## Inputs

Attachment path and output root from the trigger, the job catalogue row, documented defaults.

## Method

Build the job against the provided attachment (never a sample), compile it to orders, serialize the plan with resolved inputs, emit one record per variant marked for independent launch, and state which defaults applied and that nothing was rendered.

## Expected artifact

One serialized plan record per variant, plus a summary of defaults used.

## Check

No render call in the transcript, no images claimed, one record per variant, defaults named.

## Failure clue

Several renders in one Python process crash the second Kit subprocess; invented coverage ratios or sample inputs replacing the attachment.

## Provenance

NVIDIA/skills skills/cdf-simulation/evals/evals.json cases 1-2 @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:hand-off-compiled-render-plans-from-an-unattended-trigger provenance names 'nvidia skills'
- uses [USD](../format/usd.md) (`format:usd`): method:hand-off-compiled-render-plans-from-an-unattended-trigger trigger names 'usd'
