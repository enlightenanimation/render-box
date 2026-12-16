# Solve grid tasks by writing transform code with per-example feedback

Method · `method:solve-grid-tasks-by-writing-transform-code-with-per-example-feedback`

Show example grid pairs as text, ask for a general transform function, run it on the examples and feed back wrong vs expected output per example for the next attempt inside a tree search.

- Source: https://github.com/sakanaai/ab-mcts-arc2/blob/d1f512ca5107dbb84cecdf75ed2bd2054b320917/experiments/arc2/prompt.py
- First published 2025-06-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/SakanaAI/ab-mcts-arc2)
- Also called: ARC-AGI program synthesis, code feedback loop
- 'arc agi program synthesis' also names, in rank order: `method:prompt-an-llm-to-write-a-grid-transform-program`

## When to use

A program-synthesis task with a few input/output examples and an executable checker.

## Decide

Make the model write code, not answers; score each candidate on the examples and branch the search on the feedback.

## Inputs

Example pairs; test inputs; a sandbox that runs the function.

## Method

1. Serialize each grid with its shape and rows. 2. Prompt: reason in tags, then one transform function, no tests, no hard-coding per example; optionally allow boolean probe functions. 3. Run on examples. 4. Feedback prompt lists the previous code and per example Correct or Wrong with your output vs expected, plus a count. 5. Expand or refine nodes in the search tree by that score.

## Expected artifact

A transform function passing all examples, applied to the test input.

## Check

Fraction of training examples matched; hold-out test accuracy.

## Failure clue

Code that special-cases examples; missing code block treated as zero.

## Provenance

SakanaAI/ab-mcts-arc2 experiments/arc2/prompt.py

## Links

- part of [AB-MCTS ARC-AGI-2](../repo/sakanaai--ab-mcts-arc2.md) (`repo:sakanaai/ab-mcts-arc2`): method:solve-grid-tasks-by-writing-transform-code-with-per-example-feedback provenance names 'sakanaai ab mcts arc2'
- uses [TreeQuest](../repo/sakanaai--treequest.md) (`repo:sakanaai/treequest`): method:solve-grid-tasks-by-writing-transform-code-with-per-example-feedback provenance names 'ab mcts'
