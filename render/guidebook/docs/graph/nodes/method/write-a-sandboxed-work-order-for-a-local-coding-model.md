# Write a sandboxed work order for a local coding model

Method · `method:write-a-sandboxed-work-order-for-a-local-coding-model`

Delegate file-only tasks to a local coding model with a fixed hard-rules header (relative paths, named files only, no touching running services or model weights, no retry on refusal, mark anything unverified) followed by verified machine facts and numbered deliverables.

- Source: https://github.com/boxwrench/qwen4-35b-a3b-wrench/blob/62dcedf0194cb81279831c5d74bb7e1b974c61f4/ember/prompt-render-queue.md
- First published 2026-12-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/boxwrench/qwen4-35b-a3b-wrench)
- Also called: agent work order header, hard rules prompt, local model delegation

## When to use

A local model must write scripts or docs on a machine where a model server, GPUs or benchmarks are busy and it must not run the engines.

## Decide

Give the model files to write, not commands to run; the owner's assistant tests later.

## Inputs

the task, file list, verified machine facts, style references

## Method

Start with the hard rules: workspace is this folder, relative paths only, edit only the listed files, do not inspect processes or touch servers, containers, GPUs or benchmarks, never read weights or secrets, do not retry refused calls, mark unverified claims. State the situation with verified facts (devices, versions, what is untested). List numbered deliverables with exact behaviour, defaults (dry run first) and outputs. For fix rounds, give the observed test render and the exact faults.

## Expected artifact

the named files only, with unverified items marked

## Check

diff touches only listed files; scripts default to dry run; an owner-run test confirms behaviour

## Failure clue

model edits outside the list or kills a running server; claims of tested behaviour it could not run

## Provenance

boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-render-queue.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-blender-tour.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-prompt-library.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-voxel8.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-unity-walkthrough.md

## Links

- alternative to [Write a self-contained agent work order that re-measures first](self-contained-agent-work-order-with-step-zero-remeasure.md) (`method:self-contained-agent-work-order-with-step-zero-remeasure`): adds a reusable safety header for a model that shares a machine with running servers and cannot run the tools it scripts
- part of [qwen4-35b-a3b-wrench](../repo/boxwrench--qwen4-35b-a3b-wrench.md) (`repo:boxwrench/qwen4-35b-a3b-wrench`): method:write-a-sandboxed-work-order-for-a-local-coding-model provenance names 'boxwrench qwen4 35b a3b wrench'
