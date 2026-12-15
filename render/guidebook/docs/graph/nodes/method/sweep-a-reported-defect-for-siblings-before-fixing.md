# Sweep a reported defect for siblings before fixing

Method · `method:sweep-a-reported-defect-for-siblings-before-fixing`

Before fixing an outside bug report, reproduce it, name its class in one sentence without the tool's name, run the same input class through every tool, and fix the shared cause or file all siblings together.

- Source: https://github.com/kajisho5/ffmpeg-skill/blob/f282621d55f25e8ded02afb369e7b996918b6854/AGENTS.md
- First published 2026-09-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/kajisho5/ffmpeg-skill)
- Also called: defect class, fix the shared cause, sibling sweep, swept before fixed

## When to use

A bug report names one tool and one input in a tool family that shares helpers.

## Decide

The siblings decide where the fix belongs: one shared helper or one tool.

## Inputs

The report, a sweep runner over all tools, a plain baseline input.

## Method

1) Reproduce as written; if not, check the fixture first (generators round sizes and change formats). 2) Name the class: an input property, a shared step, a convention that differs between two code paths, a backend-version behaviour. 3) Run every tool on the bad input and the plain baseline; compare. 4) Check path parity between code paths. 5) Fix at the shared cause; the PR states what was swept and what it found, and a CI check fails a fix PR without that section.

## Expected artifact

One fix or one issue covering every affected tool, with a sweep record.

## Check

Sweep re-run after the fix: no tool fails on the class input.

## Failure clue

Fixing the reported line only; a documented example that never worked.

## Provenance

https://github.com/kajisho5/ffmpeg-skill/tree/f282621d55f25e8ded02afb369e7b996918b6854/.claude/skills/sibling-sweep/SKILL.md ; AGENTS.md

## Links

- part of [ffmpeg-skill](../repo/kajisho5--ffmpeg-skill.md) (`repo:kajisho5/ffmpeg-skill`): method:sweep-a-reported-defect-for-siblings-before-fixing provenance names 'kajisho5 ffmpeg skill'
