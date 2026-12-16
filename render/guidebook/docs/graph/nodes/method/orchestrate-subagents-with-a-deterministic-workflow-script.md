# Orchestrate subagents with a deterministic workflow script

Method · `method:orchestrate-subagents-with-a-deterministic-workflow-script`

Write the multi-agent plan as a script (pipeline or parallel stages, agent calls with options, verification and convergence steps) that runs in the background and can resume, instead of ad hoc delegation.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/workflow-authoring/SKILL.md
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: dynamic workflow, pipeline vs parallel, workflow script
- 'dynamic workflow' also names, in rank order: `method:author-a-multi-agent-workflow-script-with-fresh-eyes-and-command-gates`

## When to use

A task needs many agent runs in a fixed shape with checks between them.

## Decide

Pipeline when stages depend on each other, parallel when independent; add a verify stage and a convergence rule.

## Inputs

Stage list, agent prompts, verification command.

## Method

Write the script with agent() calls; choose pipeline or parallel per stage; add verification and retry-to-convergence; save it under the project's workflows folder; run and resume from its record.

## Expected artifact

A saved workflow file and its run record.

## Check

Re-running resumes completed stages and reaches the same final verification.

## Failure clue

Stages share mutable state or a parallel stage depends on another's output.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/workflow-authoring/SKILL.md; https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/workflow-creator/SKILL.md; https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/harness/core/src/workflows/__fixtures__/cc-2.1.260-prompts.json

## Links

- alternative to [Run a DAG of agent nodes with a separate verify node](run-a-dag-of-agent-nodes-with-a-separate-verify-node.md) (`method:run-a-dag-of-agent-nodes-with-a-separate-verify-node`): both script agent stages with a verify step
- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:orchestrate-subagents-with-a-deterministic-workflow-script provenance names 'qwenlm qwen code'
