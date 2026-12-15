# Run long agent work as project, sprint and task with resumable state and a review loop

Method · `method:project-sprint-task-hierarchy-with-review-loop`

For multi-day agent work: a project-sprint-task hierarchy, per-task JSON state an orchestrator can resume cold, each task in its own worktree, a review-feedback-modify loop until clean, and context packs for reviewer subagents.

- Source: https://github.com/lichamnesia/lich-skills/blob/ebbc355b6db90b445649efba9a58022d049c9ee2/skills/spec-driven-dev-v2/SKILL.md
- First published 2026-04-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/LichAmnesia/lich-skills)
- Also called: long-running agent, review round loop, spec driven dev v2, task state files

## When to use

An agent will run for hours or days across many files and sessions under an orchestrator.

## Decide

Isolate each task; persist state as files; loop review until no findings.

## Inputs

Project goal, sprint plan, task list, repository.

## Method

Split into sprints and tasks; write a state file per task; run each task in a fresh worktree; build a context pack for a reviewer; loop review and fixes until clean; merge and update state.

## Expected artifact

Per-task state files, reviewed commits, a resumable plan.

## Check

A cold restart resumes from state files alone; every merged task has a clean review.

## Failure clue

Lost context after a restart; tasks interfering in one checkout.

## Provenance

https://github.com/lichamnesia/lich-skills/blob/main/skills/spec-driven-dev-v2/SKILL.md

## Links

- part of [lich-skills](../repo/lichamnesia--lich-skills.md) (`repo:lichamnesia/lich-skills`): method:project-sprint-task-hierarchy-with-review-loop provenance names 'lichamnesia lich skills'
