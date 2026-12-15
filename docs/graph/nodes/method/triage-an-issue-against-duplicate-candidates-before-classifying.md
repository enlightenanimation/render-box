# Triage an issue against duplicate candidates before classifying

Method · `method:triage-an-issue-against-duplicate-candidates-before-classifying`

An issue bot reads the issue, opens every similar candidate from a local index and compares symptoms and cause (never titles), searches for merged fixes, classifies, then branches: reproduce and fix a bug, close a duplicate, or post one comment.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/python/robomp/src/prompts/kickoff_issue.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: issue bot, robomp

## When to use

An automated agent answers new GitHub issues and PRs.

## Decide

Classify only after comparing candidates by cause; each class has one fixed response path.

## Inputs

Issue body and comments, similarity candidates, search tool, working branch.

## Method

Phase lists per job: triage (classify, respond), PR review (orient, classify, review once), follow-up. Bugs need a recorded reproduction before a fix PR; unreproducible bugs get a fixed comment.

## Expected artifact

A classified issue with exactly one action.

## Check

Sample closed duplicates and confirm the cause matches.

## Failure clue

Duplicates closed on title similarity alone.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/python/robomp/src/prompts/kickoff_issue.md ; python/robomp/src/prompts/todo_phases.toml

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:triage-an-issue-against-duplicate-candidates-before-classifying provenance names 'can1357 oh my pi'
