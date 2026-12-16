# Fan out one detection skill per worker agent

Method · `method:fan-out-one-detection-skill-per-worker-agent`

An orchestrator classifies the target, picks the relevant detection skills, and runs each in its own worker that loads exactly one skill and returns structured findings for a separate reviewer stage.

- Source: https://github.com/tencent/ai-infra-guard/blob/97755a63a24905acfab403dfca9ad5cd42d9d8c8/agent-scan/agent_scan/prompt/system/agent_vulnerability_detector.md
- First published 2024-12-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tencent/AI-Infra-Guard)
- Also called: one skill per agent, orchestrator workers, skill runner

## When to use

Many independent checks must run against one target without one long prompt diluting each.

## Decide

Keep each worker to a single skill and a fixed output block; classification and reporting belong to other stages.

## Inputs

Target description, a library of detection skills, an output schema.

## Method

Recon the target; select skills by its capabilities; spawn one worker per skill with only that skill loaded; collect structured blocks; hand them to the review and report stages.

## Expected artifact

A set of per-skill structured findings ready for review.

## Check

Each worker output parses against the schema and names its skill.

## Failure clue

Workers drifting into other checks or writing prose reports.

## Provenance

AI-Infra-Guard agent-scan system prompts

## Links

- part of [ai-infra-guard](../repo/tencent--ai-infra-guard.md) (`repo:tencent/ai-infra-guard`): method:fan-out-one-detection-skill-per-worker-agent provenance names 'ai infra guard'
