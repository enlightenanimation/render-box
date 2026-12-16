# Ask asynchronous questions and proceed on revisable assumptions

Method · `method:ask-async-questions-and-proceed-on-revisable-assumptions`

In act mode the agent assumes and proceeds when an assumption is cheap to revise, asks a non-blocking question for preferences while continuing independent work, and blocks only for decisions progress depends on; plan mode ends with a reviewable proposal.

- Source: https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/crates/grida-agent-master/src/prompts/questions-act.md
- First published 2021-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/gridaco/grida)
- Also called: ask or assume, plan mode, question async
- 'plan mode' also names, in rank order: `method:plan-read-only-then-execute-the-approved-plan`

## When to use

Designing when an agent should ask the person versus proceed.

## Decide

Revisable: assume. Preference with other work left: ask async and wait a short time. Blocking decision: ask and stop.

## Inputs

Mode, open decisions.

## Method

Classify each open decision; ask with the matching tool; continue independent work; adopt the answer or the stated assumption after the wait.

## Expected artifact

Progress with recorded assumptions and answers.

## Check

Blocking questions are rare and each has a stated reason.

## Failure clue

Agent stalls on trivia or silently decides consequential choices.

## Provenance

https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/crates/grida-agent-master/src/prompts/questions-act.md; https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/crates/grida-agent-master/src/prompts/questions-async.md; https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/crates/grida-agent-master/src/prompts/plan.md

## Links

- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:ask-async-questions-and-proceed-on-revisable-assumptions provenance names 'gridaco grida'
