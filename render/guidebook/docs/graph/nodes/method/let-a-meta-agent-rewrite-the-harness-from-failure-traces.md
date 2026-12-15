# Let a meta-agent rewrite the harness from failure traces

Method · `method:let-a-meta-agent-rewrite-the-harness-from-failure-traces`

A second agent reads the task agent's failed trajectories and edits the harness (prompts, validators, format checks, memory) over many iterations, scored on a fixed benchmark.

- Source: https://github.com/kevinrgu/autoagent/blob/d18485adea0b3f0d8e8ab6085dc70f0f2143ac78/program.md
- Status: proposed
- First published 2026-04-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/thirdlayerinc/autoagent)
- Also called: AutoAgent, harness engineering loop, self-optimising harness
- 'autoagent' also names, in rank order: `repo:kevinrgu/autoagent`

## When to use

A harness keeps failing the same kinds of task and hand-tuning prompts has plateaued.

## Decide

Hand the harness itself to a meta-agent with a fixed benchmark as the only judge; prefer the same model family for meta and task agents.

## Inputs

Benchmark tasks with automatic scores; recorded failure trajectories; editable harness files.

## Method

Run the task agent; collect failures; meta-agent reads them and proposes harness edits such as new validators or verification loops; rerun the benchmark; keep edits that raise the score; repeat for hours.

## Expected artifact

A versioned harness with added checks and a score history per iteration.

## Check

Score on a held-out task split rises, not only on the tuning split.

## Failure clue

Gains on the tuning tasks but flat or worse on held-out tasks means the meta-agent overfit the benchmark.

## Provenance

github.com/kevinrgu/autoagent; saved reference

## Links

- implements [AutoAgent](../repo/kevinrgu--autoagent.md) (`repo:kevinrgu/autoagent`): method:let-a-meta-agent-rewrite-the-harness-from-failure-traces provenance names 'kevinrgu autoagent'

## Linked from

- [Turn session corrections into written taste rules](turn-session-corrections-into-written-taste-rules.md) (`method:turn-session-corrections-into-written-taste-rules`) alternative to this
