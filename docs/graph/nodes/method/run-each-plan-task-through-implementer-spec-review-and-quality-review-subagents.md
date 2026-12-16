# Run each plan task through implementer, spec-review and quality-review subagents

Method · `method:run-each-plan-task-through-implementer-spec-review-and-quality-review-subagents`

Execute a written plan task by task: a fresh implementer subagent builds and self-reviews, then a spec reviewer checks it matches the task, then a code-quality reviewer; failures go back to the implementer before the task is marked done.

- Source: https://github.com/zai-org/zcode/blob/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/superpowers-plugin/skills/subagent-driven-development/SKILL.md
- First published 2026-09-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/zai-org/ZCode)
- Also called: executing plans, implementer prompt, spec reviewer, subagent driven development, two stage review
- 'subagent driven development' also names, in rank order: `repo:obra/superpowers`

## When to use

A written implementation plan exists and its tasks are mostly independent.

## Decide

Same session with a fresh subagent per task when tasks are independent; a separate session with checkpoints when not; brainstorm and write the plan first when there is none.

## Inputs

The plan with each task's full text, repo context, reviewer prompt templates.

## Method

1) Extract every task with full text into a todo list. 2) Dispatch an implementer subagent with the task; answer its questions. 3) It implements, tests, commits, self-reviews. 4) Dispatch a spec reviewer: does the code match the task, nothing missing, nothing extra? Loop fixes. 5) Only then dispatch a code-quality reviewer; loop fixes. 6) Mark done and continue. 7) After the last task, one reviewer reads the whole change; then finish the branch.

## Expected artifact

A series of commits, each passed by a spec review then a quality review, plus a final whole-change review.

## Check

Each task has both review verdicts recorded; the final reviewer finds no cross-task gaps.

## Failure clue

Quality review run before spec compliance; reviewers fed the implementer's summary instead of the code; tasks marked done on the implementer's word.

## Provenance

https://github.com/zai-org/ZCode/tree/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/superpowers-plugin/skills/subagent-driven-development/

## Links

- part of [superpowers (obra)](../repo/obra--superpowers.md) (`repo:obra/superpowers`): method:run-each-plan-task-through-implementer-spec-review-and-quality-review-subagents provenance names 'subagent driven development'
- part of [ZCode](../repo/zai-org--zcode.md) (`repo:zai-org/zcode`): method:run-each-plan-task-through-implementer-spec-review-and-quality-review-subagents provenance names 'zai org zcode'
