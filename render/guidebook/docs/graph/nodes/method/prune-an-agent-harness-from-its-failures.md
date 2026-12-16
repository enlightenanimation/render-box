# Prune an agent harness from its failures

Method · `method:prune-an-agent-harness-from-its-failures`

Keep an agent harness small: each recorded failure becomes a short rule, rules that do not change outcomes are deleted, and rules that matter are enforced by scripts.

- Source: no primary locator meeting the rule for this node type has been verified
- Status: proposed
- First published: unknown (no locator is recorded for it)
- Also called: agent rules, fewer tools, harness pruning

## When to use

An agent harness has grown many tools and instructions and its success rate is flat or falling.

## Decide

Remove tools and rules that are not exercised by failures; keep a few sharp tools and script-enforced rules.

## Inputs

Failure log of agent runs; current tool list and instruction file.

## Method

Write each observed failure as one concrete rule; rerun the eval set with and without each rule and tool; delete those with no effect; turn the remaining critical rules into scripted checks; repeat on a schedule.

## Expected artifact

Smaller tool list and instruction file plus a set of check scripts.

## Check

Eval success rate does not drop after each deletion; scripted checks fire on the original failures.

## Failure clue

Success drops after pruning a tool: it was carrying an undocumented case; restore it and write the case down.

## Provenance

saved reference (Vercel agent tool reduction, summary of 57 papers)

## Linked from

- [Review an agent trajectory into harness fixes](review-an-agent-trajectory-into-harness-fixes.md) (`method:review-an-agent-trajectory-into-harness-fixes`) alternative to this
