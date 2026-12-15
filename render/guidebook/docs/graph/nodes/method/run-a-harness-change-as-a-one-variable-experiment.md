# Run a harness change as a one-variable experiment

Method · `method:run-a-harness-change-as-a-one-variable-experiment`

State a hypothesis, pin model and tools, record a repeated-run baseline on a small end-to-end eval not written by the agent under test, change one thing, and compare pass rate, flipped tasks, requests, tokens, cache hits and time.

- Source: https://github.com/minimax-ai/mcode-stack/blob/0db1b4fb3b6270e173080d87b72c28516b299ddd/stacks/ronny/skills/harness-experiment/SKILL.md
- First published 2026-10-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/mcode-stack)
- Also called: agent eval ab test, flipped tasks, harness experiment, prompt change experiment

## When to use

Before and after changing a prompt, tool, skill, subagent layout or compaction rule.

## Decide

Exactly one change per experiment; a rule-breaking gain is a loss; mixed evidence keeps the simpler version.

## Inputs

Golden tasks covering production chains and must-not-break rules, pinned settings.

## Method

Write the hypothesis; run each task several times for baseline; make one change; rerun; tabulate per-task pass rates, flips both ways, requests, tokens, cache hit rate and wall time; read the trajectory of every flipped task; record hypothesis, numbers, flips and decision next to the code.

## Expected artifact

An experiment record with measured numbers and a keep or revert decision.

## Check

Numbers reported with run counts; every flip explained.

## Failure clue

Single-run comparisons, several changes at once, averages hiding new failures.

## Provenance

MiniMax-AI/mcode-stack stacks/ronny/skills/harness-experiment/SKILL.md

## Links

- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`): method:run-a-harness-change-as-a-one-variable-experiment provenance names 'minimax ai mcode stack'
- uses [Review an agent trajectory into harness fixes](review-an-agent-trajectory-into-harness-fixes.md) (`method:review-an-agent-trajectory-into-harness-fixes`): method:review-an-agent-trajectory-into-harness-fixes method names 'harness experiment'
