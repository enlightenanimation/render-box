# Optimize an agent system prompt against an eval set

Method · `method:optimize-an-agent-system-prompt-against-an-eval-set`

Improve an agent by editing only its system prompt in a loop scored on a held-out task set, with feedback from failures folded back into the prompt.

- Status: proposed
- Also called: CLAUDE.md tuning, prompt learning, prompt optimization

## When to use

An agent harness underperforms and architecture or model changes are expensive.

## Decide

Change the prompt only; keep changes that raise held-out score.

## Inputs

System prompt; task set split into train and held-out; grader.

## Method

Run the agent on training tasks; have a model summarise failure causes into prompt edits; rerun; keep edits that raise held-out score; stop when gains flatten.

## Expected artifact

Revised system prompt or rules file with a score history.

## Check

Held-out score rises (reported about 10 percent on SWE-bench for Claude Code).

## Failure clue

Train score rises but held-out falls: the prompt is overfitting task specifics.

## Provenance

post:1991567199883129309 (Arize prompt learning)

## Links

- part of [Arize Prompt Learning](../project/arize-prompt-learning.md) (`project:arize-prompt-learning`)
