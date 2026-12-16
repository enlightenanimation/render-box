# Review a document with parallel style and content agents and an issue tracker

Method · `method:review-a-document-with-parallel-style-and-content-agents-and-an-issue-tracker`

Run a style reviewer and a content reviewer in parallel, merge findings into a state file of issues with statuses, fix, and re-evaluate until issues are verified fixed.

- Source: https://github.com/tldraw/tldraw/blob/ae0ca9ff4d5e908db3f8d33508e539414f45b45b/pnpm-lock.yaml
- First published 2021-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/tldraw/tldraw)
- Also called: doc review loop, parallel reviewers

## When to use

An article or doc page must meet a voice guide and be accurate.

## Decide

Separate readability/voice judgment from completeness/accuracy judgment; keep issue state across rounds.

## Inputs

Target document, style guide, source code for accuracy.

## Method

Create an issue tracker file; run both reviewers in parallel; add new issues and re-check old ones; summarize and ask whether to improve, complete or stop; fix; loop evaluation; mark issues verified-fixed only after a reviewer confirms.

## Expected artifact

Revised document and a tracker with each issue's final status.

## Check

Tracker shows no pending issues and each fix was re-verified by a reviewer.

## Failure clue

Rediscovering the same issues each round; fixes never re-checked.

## Provenance

repo:tldraw/tldraw skills/review-docs/SKILL.md

## Links

- part of [tldraw](../repo/tldraw--tldraw.md) (`repo:tldraw/tldraw`): method:review-a-document-with-parallel-style-and-content-agents-and-an-issue-tracker provenance names 'tldraw tldraw'
