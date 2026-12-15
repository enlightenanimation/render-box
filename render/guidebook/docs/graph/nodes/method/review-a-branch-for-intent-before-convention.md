# Review a branch for intent before convention

Method · `method:review-a-branch-for-intent-before-convention`

An agent code review first checks that the change actually solves the stated problem (passing checks do not show that), then applies a chosen lens: repository conventions, general engineering judgement, or both; fixes run automatically or interactively.

- Source: https://github.com/babylonjs/babylon.js/blob/f470116247f55e6e91545d0199da828f9a7a2c39/.github/skills/code-review/SKILL.md
- First published 2013-06-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/BabylonJS/Babylon.js)
- Also called: code review skill, create pr orchestrator, review lens instructions agnostic

## When to use

Reviewing an agent-written branch before a pull request.

## Decide

Intent check first; lens selection second; a separate orchestrator merges upstream, self-reviews, opens and monitors the PR.

## Inputs

Branch diff against base, linked issue or description, repository instruction files.

## Method

Derive the intended behaviour from the issue and description; trace whether the diff achieves it, including untested paths; then review under the chosen lens; report or apply fixes; for a PR, loop: merge upstream, self-review, push, monitor checks and comments, iterate.

## Expected artifact

Review findings, optional fix commits, a PR status table.

## Check

Each finding names a file and line; intent mismatch reported separately from style.

## Failure clue

A green CI taken as proof the feature works.

## Provenance

babylonjs/babylon.js .github/skills/code-review, create-pr, monitor-pr SKILL.md

## Links

- part of [Babylon.js](../repo/babylonjs--babylon.js.md) (`repo:babylonjs/babylon.js`): method:review-a-branch-for-intent-before-convention provenance names 'babylonjs babylon js'
