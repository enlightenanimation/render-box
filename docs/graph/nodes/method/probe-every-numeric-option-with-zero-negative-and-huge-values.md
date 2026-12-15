# Probe every numeric option with zero, negative and huge values

Method · `method:probe-every-numeric-option-with-zero-negative-and-huge-values`

Give every integer or number option of every tool the values 0, -1 and a billion on its minimal call, dry run first, then really run the survivors under a timeout and classify each as hang, out-of-range write, raw backend error, or undocumented meaning.

- Source: https://github.com/kajisho5/ffmpeg-skill/blob/f282621d55f25e8ded02afb369e7b996918b6854/tests/test_contract.py
- First published 2026-09-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/kajisho5/ffmpeg-skill)
- Also called: boundary values CLI, edge value probe, idempotence check, option fuzzing

## When to use

A tool set with many numeric flags whose tests only use the values their authors had in mind.

## Decide

A refusal naming the range is the good answer; read documented decisions before calling a run a defect.

## Inputs

Machine-readable contract of tools and options, a short test clip.

## Method

1) Generate calls: each numeric option x {0, -1, 1e9}, one at a time, with dry run; list those that ran or hung. 2) Drop rows the help already explains. 3) Run the rest for real under a 40 s timeout. 4) Classify: no answer -> needs an upper bound; file written outside help range -> needs a refusal; backend error -> refuse earlier; 0 or negative with no stated meaning -> document or refuse. 5) Check free properties: running twice changes nothing more; inverse pairs restore the shape.

## Expected artifact

A table of edge calls with class and required fix.

## Check

Re-run after fixes: every former hang or silent write now refuses with the range.

## Failure clue

Only dry runs, which skip backend checks; treating a decided default as a bug.

## Provenance

https://github.com/kajisho5/ffmpeg-skill/tree/f282621d55f25e8ded02afb369e7b996918b6854/.claude/skills/edge-probe/SKILL.md ; tests/edge_values.py

## Links

- part of [ffmpeg-skill](../repo/kajisho5--ffmpeg-skill.md) (`repo:kajisho5/ffmpeg-skill`): method:probe-every-numeric-option-with-zero-negative-and-huge-values provenance names 'kajisho5 ffmpeg skill'
- verifies [Edit media through self-verifying FFmpeg tools in a fixed chain](edit-media-through-self-verifying-ffmpeg-tools-in-a-fixed-chain.md) (`method:edit-media-through-self-verifying-ffmpeg-tools-in-a-fixed-chain`): method:probe-every-numeric-option-with-zero-negative-and-huge-values provenance names 'ffmpeg skill'
