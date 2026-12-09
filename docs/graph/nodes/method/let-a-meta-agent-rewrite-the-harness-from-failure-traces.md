# Let a meta-agent rewrite the harness from failure traces

Method · `method:let-a-meta-agent-rewrite-the-harness-from-failure-traces`

A second agent reads the task agent's failed trajectories and edits the harness (prompts, validators, format checks, memory) over many iterations, scored on a fixed benchmark.

- Status: proposed
- Also called: AutoAgent, harness engineering loop, self-optimising harness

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

github.com/kevinrgu/autoagent; post:2040411682355511646

## Links

- implements [AutoAgent](../repo/kevinrgu--autoagent.md) (`repo:kevinrgu/autoagent`)

## Linked from

- [Search solver strategies for one problem family in an autonomous research loop](search-solver-strategies-in-an-autonomous-research-loop.md) (`method:search-solver-strategies-in-an-autonomous-research-loop`) alternative to this
- [Turn session corrections into written taste rules](turn-session-corrections-into-written-taste-rules.md) (`method:turn-session-corrections-into-written-taste-rules`) alternative to this
