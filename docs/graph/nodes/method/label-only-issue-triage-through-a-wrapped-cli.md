# Label-only issue triage through a wrapped CLI

Method · `method:label-only-issue-triage-through-a-wrapped-cli`

An agent triages issues by reading them and existing labels, and may only add or remove labels through a wrapper exposing a few subcommands.

- Source: https://github.com/anthropics/claude-code/blob/c068eb9daee2cfc131507abe755b05bfddd334d1/CHANGELOG.md
- First published 2025-02-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/anthropics/claude-code)
- Also called: issue triage, restricted tools
- 'issue triage' also names, in rank order: `method:triage-and-fix-only-bounded-reproducible-bugs`

## When to use

Automating issue labeling with an agent in CI.

## Decide

Allow no comments; restrict the CLI to listed subcommands.

## Inputs

Issue, label list.

## Method

Read issue and comments, search similar issues, choose labels from the existing set, apply label edits only.

## Expected artifact

Updated labels on the issue.

## Check

No comments posted; labels exist in the repository set.

## Failure clue

Agent inventing labels or posting messages.

## Provenance

anthropics/claude-code .claude/commands/triage-issue.md

## Links

- part of [Claude Code](../repo/anthropics--claude-code.md) (`repo:anthropics/claude-code`): method:label-only-issue-triage-through-a-wrapped-cli provenance names 'anthropics claude code'
