# Issue an independent review sheet with severity, evidence and owner

Method · `method:issue-an-independent-review-sheet-with-severity-evidence-and-owner`

A reviewer who did not write the work lists each problem as severity, id and title, then location, evidence, impact, required change and rule, and routes it back to the owning stage without editing the work.

- Source: https://github.com/zenstory-ai/drama-skills/blob/028d8698c5ce18d66dba4d6e975fa82fb294869e/tests/test_dashboard_server.py
- First published 2026-07-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/zenstory-ai/drama-skills)
- Also called: blocker major minor, continuity review, independent review, review issue sheet
- 'independent review' also names, in rank order: `verifier:independent-fresh-session-build-review-against-frozen-requirements`

## When to use

A script, storyboard, prompt set or cut must be checked before the next stage.

## Decide

Review never edits the source or triggers generation; self-review is labelled as such.

## Inputs

Work under review, stage rubric, continuity locks.

## Method

Open only the checklist for the stage under review; for each issue write severity, id, title, location, evidence, impact, change requirement naming the owning stage, and rule id; give an overall verdict; check cross-shot continuity (axis, position, gaze, held items, states, seams).

## Expected artifact

A review document with a verdict and issue list.

## Check

Each issue cites a location and rule; owners can act without asking.

## Failure clue

Reviewer rewrites the work, vague issues without location.

## Provenance

zenstory-ai/drama-skills skills/short-drama-review/SKILL.md, references/rubric-*.md

## Links

- part of [drama-skills](../repo/zenstory-ai--drama-skills.md) (`repo:zenstory-ai/drama-skills`): method:issue-an-independent-review-sheet-with-severity-evidence-and-owner provenance names 'zenstory ai drama skills'
