# Cut agent cost with learned micro-skills, tool pruning and a loop guard

Method · `method:cut-agent-cost-with-learned-micro-skills-tool-pruning-and-a-loop-guard`

Read finished agent sessions in a repository to learn short repository facts to inject at session start, deny tools never used there, and interrupt repeated identical failures, reducing cost without changing the model.

- Also called: TokenEconomizer, agent cost, loop guard, micro skills, tool pruning

## When to use

Coding or harness agents run many sessions in one repository and repeatedly rediscover the same facts, carry unused tool definitions, or loop on one error.

## Decide

Learn from completed sessions, not upfront configuration; inject only facts that recur; prune tools by evidence of non-use; step in after the same failure repeats.

## Inputs

Session logs per agent; tool call history; per-repository state.

## Method

Parse finished session logs. Extract facts that several sessions had to rediscover (how to run tests, build order) and inject them as a small block at session start once they stabilise. Propose a deny list for tools with no use in this repository and let the user apply or undo it. Watch per-call failures and nudge the agent to change approach after the same error repeats. Measure cost and pass rate per session against the baseline.

## Expected artifact

Per-repository micro-skill block, tool deny list and loop-guard state, with a cost ledger.

## Check

Lower mean session cost with equal or better task pass rate on a held benchmark.

## Failure clue

Injected facts that went stale; pruning a tool a rare task needs; a guard that interrupts legitimate retries.

## Provenance

microsoft/TokenEconomizer README.md, CLAUDE.md, docs/PLUGIN.md @7993da53; arXiv:2610.22732

## Links

- alternative to [Prune an agent harness from its failures](prune-an-agent-harness-from-its-failures.md) (`method:prune-an-agent-harness-from-its-failures`): Both shrink a harness from evidence; this learns repository facts and tool non-use automatically from session logs and adds a loop guard.
- part of [TokenEconomizer](../repo/microsoft--tokeneconomizer.md) (`repo:microsoft/tokeneconomizer`)
