# Record intentional odd behaviour as decision files with pinning tests

Method · `method:record-intentional-odd-behaviour-as-decision-files-with-pinning-tests`

Keep one file per design decision that looks like a bug, each with its rationale and the test that pins it, and require reviewers and agents to read them before reporting a defect.

- Source: https://github.com/kajisho5/ffmpeg-skill/blob/f282621d55f25e8ded02afb369e7b996918b6854/AGENTS.md
- First published 2026-09-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/kajisho5/ffmpeg-skill)
- Also called: decision records, design decisions, false defect reports, looks like a bug

## When to use

Agents and outside reviewers keep reporting deliberate behaviour as defects.

## Decide

Report a recorded decision only when its rationale no longer holds, naming the wrong sentence.

## Inputs

The behaviour, why it is chosen, a test that fixes it in place.

## Method

1) Write a dated file per decision: behaviour, rationale, pinning test. 2) Point the agent instructions at the folder before any defect report. 3) Verify findings against the tree at the reviewed commit, not a summary. 4) Changes record themselves as changelog fragments to avoid PR conflicts.

## Expected artifact

A decisions folder with one file per decision and its test.

## Check

Each decision's pinning test exists and passes; defect reports cite a decision when they contest one.

## Failure clue

Decisions living only in chat; reviews based on summaries of the tree.

## Provenance

https://github.com/kajisho5/ffmpeg-skill/tree/f282621d55f25e8ded02afb369e7b996918b6854/docs/design-decisions.d/ ; AGENTS.md

## Links

- part of [ffmpeg-skill](../repo/kajisho5--ffmpeg-skill.md) (`repo:kajisho5/ffmpeg-skill`): method:record-intentional-odd-behaviour-as-decision-files-with-pinning-tests provenance names 'kajisho5 ffmpeg skill'
