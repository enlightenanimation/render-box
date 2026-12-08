# Review a diff intent-blind in a fresh context

Method · `method:review-a-diff-intent-blind-in-a-fresh-context`

A reviewer agent that was not told the task gathers the diff itself, reads every touched file in full and their callers, infers what the change should do from the code, and reports defects by priority.

- Also called: code review agent, fresh context review, intent blind review, reviewer subagent

## When to use

An agent finished a change and needs a check not anchored on its own explanation.

## Decide

Do not pass the intent; treat any summary as a claim to verify; review whole files, not hunks.

## Inputs

Repository with uncommitted or branch changes.

## Method

Collect git status and diffs yourself; read each touched file in full; follow callers one level out; check correctness first, then robustness, concurrency, performance, style; report each finding with file and line.

## Expected artifact

Prioritised findings list.

## Check

Each finding is reproducible from the cited lines.

## Failure clue

Reviewing a pasted diff; trusting the author's summary.

## Provenance

chrxh/alien .claude/agents/reviewer.md

## Links

- alternative to [Fan out bounded reviewers and reconcile structured findings](fan-out-bounded-reviewers-and-reconcile-structured-findings.md) (`method:fan-out-bounded-reviewers-and-reconcile-structured-findings`): a single reviewer deliberately denied the author's intent
- part of [ALIEN](../repo/chrxh--alien.md) (`repo:chrxh/alien`)
