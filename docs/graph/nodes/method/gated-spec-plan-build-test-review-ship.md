# Gated spec, plan, build, test, review, ship lifecycle for an agent

Method · `method:gated-spec-plan-build-test-review-ship`

Six phases each with exit criteria and an excuse table; the agent may not advance until the current gate is closed, so work is specified before built and verified before reviewed.

- Source: https://github.com/lichamnesia/lich-skills/blob/main/skills/spec-driven-dev/SKILL.md
- Also called: SDD, phase gates, spec driven development

## When to use

A feature or project touching more than one file, or vague requirements.

## Decide

Close each phase's gate before the next; write the spec as testable acceptance criteria.

## Inputs

Requirements, repository, test commands.

## Method

Write a spec with acceptance criteria; plan small vertical slices; build one slice; test against the criteria; review the diff; ship with notes.

## Expected artifact

Spec, plan, tested commits, review notes.

## Check

Every acceptance criterion maps to a passing test.

## Failure clue

Code written before a spec; review of untested work.

## Provenance

https://github.com/lichamnesia/lich-skills/blob/main/skills/spec-driven-dev/SKILL.md

## Links

- part of [lich-skills](../repo/lichamnesia--lich-skills.md) (`repo:lichamnesia/lich-skills`)

## Linked from

- [Run long agent work as project, sprint and task with resumable state and a review loop](project-sprint-task-hierarchy-with-review-loop.md) (`method:project-sprint-task-hierarchy-with-review-loop`) supersedes this
