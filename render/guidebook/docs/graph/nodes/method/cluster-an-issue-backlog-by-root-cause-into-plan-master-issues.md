# Cluster an issue backlog by root cause into plan-master issues

Method · `method:cluster-an-issue-backlog-by-root-cause-into-plan-master-issues`

Treat issues as symptom data: group them by the architectural defect that produces them, open one plan-master issue per defect, redirect children with a standard comment and close each cluster with one architectural fix.

- Source: https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/oh-my-issues/SKILL.md
- First published 2025-08-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/thedotmack/claude-mem)
- Also called: backlog triage, issue clustering, root cause grouping

## When to use

Dozens of open reports share a few underlying defects.

## Decide

The unit of work is the defect, not the report.

## Inputs

Open issue list with bodies and labels.

## Method

1) Read every issue and tag a suspected root cause. 2) Merge tags into a small set of defects with evidence. 3) Open one plan-master issue per defect listing its children. 4) Comment on each child pointing to its master. 5) Ship one fix per master that closes all its children.

## Expected artifact

A short list of master issues, each with child links and a fix plan.

## Check

Every open issue belongs to exactly one master or is marked unique.

## Failure clue

Masters that mix unrelated symptoms, so one fix closes reports it did not cure.

## Provenance

https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/oh-my-issues/SKILL.md

## Links

- part of [claude-mem](../repo/thedotmack--claude-mem.md) (`repo:thedotmack/claude-mem`): method:cluster-an-issue-backlog-by-root-cause-into-plan-master-issues provenance names 'thedotmack claude mem'
