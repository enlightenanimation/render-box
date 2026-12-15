# Optimize an agent system prompt against an eval set

Method · `method:optimize-an-agent-system-prompt-against-an-eval-set`

Improve an agent by editing only its system prompt in a loop scored on a held-out task set, with feedback from failures folded back into the prompt.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/tools/ratchet.md
- Status: proposed
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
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

saved reference (Arize prompt learning)

## Links

- part of [Arize Prompt Learning](../project/arize-prompt-learning.md) (`project:arize-prompt-learning`): method:optimize-an-agent-system-prompt-against-an-eval-set provenance names 'arize prompt learning'
- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): graph-locators.json: definition read in can1357/oh-my-pi at 28d999a1b096beb5f5790340038ef2549b40b13c, packages/coding-agent/src/prompts/tools/ratchet.md

## Linked from

- [Hierarchical reflective prompt optimization](hierarchical-reflective-prompt-optimization.md) (`method:hierarchical-reflective-prompt-optimization`) alternative to this
- [Optimize tool descriptions against a tool-use eval](optimize-tool-descriptions-against-a-tool-use-eval.md) (`method:optimize-tool-descriptions-against-a-tool-use-eval`) uses this
