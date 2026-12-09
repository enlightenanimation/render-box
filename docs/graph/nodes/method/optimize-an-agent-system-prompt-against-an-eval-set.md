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

## Linked from

- [Generate a synthetic eval set from traces](generate-a-synthetic-eval-set-from-traces.md) (`method:generate-a-synthetic-eval-set-from-traces`) requires this
- [Hierarchical reflective prompt optimization](hierarchical-reflective-prompt-optimization.md) (`method:hierarchical-reflective-prompt-optimization`) alternative to this
- [Keep template variables out of reflective prompt rewrites](keep-template-variables-out-of-reflective-prompt-rewrites.md) (`method:keep-template-variables-out-of-reflective-prompt-rewrites`) requires this
- [Measure skill text against need and no-need scenarios](measure-skill-text-against-need-and-no-need-scenarios.md) (`method:measure-skill-text-against-need-and-no-need-scenarios`) alternative to this
- [Optimize tool descriptions against a tool-use eval](optimize-tool-descriptions-against-a-tool-use-eval.md) (`method:optimize-tool-descriptions-against-a-tool-use-eval`) requires this
- [Behavioural agent evals with usually-passes and always-passes policies](../verifier/behavioral-agent-evals-with-usually-and-always-pass-policies.md) (`verifier:behavioral-agent-evals-with-usually-and-always-pass-policies`) verifies this
- [Skill with/without lift measurement](../verifier/skill-with-without-lift.md) (`verifier:skill-with-without-lift`) alternative to this
