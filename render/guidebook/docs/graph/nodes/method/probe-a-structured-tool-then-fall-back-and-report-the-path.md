# Probe for a structured tool, fall back to the manual chain, and report which path was used

Method · `method:probe-a-structured-tool-then-fall-back-and-report-the-path`

Before trusting a one-shot JSON report tool, the agent probes that it exists and its output validates against a locked schema; otherwise it runs the manual command chain, and always states which path produced the answer.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/plugins/nvidia-doca/skills/doca-structured-tools-contract/SKILL.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: probe then fallback, schema-locked tool output, structured tools contract

## When to use

An environment may or may not have a helper that emits one JSON report replacing several manual commands.

## Decide

Use the structured output only when the probe succeeds and it validates against the schema; else fall back.

## Inputs

The probe command, the locked JSON schema, the manual command chain.

## Method

Run the probe first, never assume the tool. Validate its output against the schema held in one contract skill; per-skill overlays may use a schema but not redefine it. Invent no fields. On a failed probe or invalid output walk the manual chain and synthesise the same answer. Open the answer with the path taken and the probe failure reason.

## Expected artifact

An answer prefixed with the tool path or the fallback reason, matching the schema fields.

## Check

The reported path matches what actually ran; no field appears that the schema lacks.

## Failure clue

Answer quotes schema fields the tool never printed; the fallback is silent.

## Provenance

NVIDIA/skills plugins/nvidia-doca/skills/doca-structured-tools-contract/SKILL.md @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:probe-a-structured-tool-then-fall-back-and-report-the-path provenance names 'nvidia skills'
