# Evaluate an agent as a task of dataset, solver and scorer in a sandbox

Method · `method:evaluate-an-agent-as-dataset-solver-scorer-in-a-sandbox`

Define an eval as samples, a solver or agent that acts with tools inside a container sandbox, and a scorer; log every event, and reuse the same frame for bridged external agents, human baselines and computer use.

- Source: https://github.com/ukgovernmentbeis/inspect_ai/blob/e7427351624c8cbdb093c01301649e9919a17323/CHANGELOG.md
- First published 2023-11-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/UKGovernmentBEIS/inspect_ai)
- Also called: agent eval, inspect ai, llm eval framework, sandbox eval
- 'inspect ai' also names, in rank order: `repo:ukgovernmentbeis/inspect_ai`

## When to use

You need repeatable, logged evaluations of a model or agent, including tool use and file systems.

## Decide

Pick the scorer type (exact, model-graded, custom); run tools in a sandbox for anything that executes code; bridge an existing agent instead of rewriting it.

## Inputs

Dataset of samples, solver/agent, tools, sandbox compose file, scorer.

## Method

Write the task; attach a sandbox; run across models; inspect logs in the viewer; analyse logs as data frames; add human or approval agents where needed.

## Expected artifact

Eval logs with per-sample transcripts, scores and timings.

## Check

Logs replay; a human baseline or reference solution scores as expected.

## Failure clue

Scorer that reads only the final message while the task leaves state in files; tools run outside the sandbox.

## Provenance

ukgovernmentbeis/inspect_ai examples/ (bridge, computer, human, evals_in_eval, skills), docs/

## Links

- part of [Inspect](../repo/ukgovernmentbeis--inspect_ai.md) (`repo:ukgovernmentbeis/inspect_ai`): method:evaluate-an-agent-as-dataset-solver-scorer-in-a-sandbox method names 'inspect'
