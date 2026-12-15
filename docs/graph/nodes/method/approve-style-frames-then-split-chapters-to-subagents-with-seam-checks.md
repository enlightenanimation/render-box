# Approve style frames, then split chapters to subagents with seam checks

Method · `method:approve-style-frames-then-split-chapters-to-subagents-with-seam-checks`

Production brief: get style frames, a short sample and music options approved first, then give each chapter to one subagent owning its own files, with contact sheets and seam frame checks.

- Source: https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/prompts/thinkszyg-886066.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/yihui-dev/awesome-opus5-5-videos)
- Also called: contact sheet check, style frames first, subagent per chapter

## When to use

A long code film made by several agents in parallel.

## Decide

Gate the look on a cheap sample, then parallelise by chapter with strict file ownership.

## Inputs

Copy table, style options, music options, chapter list.

## Method

Deliver 3 style frames, a 10 s sample and 30 s music options for choice; use only supplied copy; assign chapters to subagents who edit only their files; each produces a contact sheet and frame-by-frame seam images; run a final self-check and write a report.

## Expected artifact

Approved look, chapter renders, contact sheets, a self-check report.

## Check

Seam frames between chapters show no jump in colour, position or timing; on-screen text equals the copy table.

## Failure clue

Chapters drift apart in style; subagents overwrite shared files.

## Provenance

github.com/yihui-dev/awesome-opus5-5-videos@92aee2f5 prompts/ (production brief skeleton prompt)

## Links

- part of [awesome-opus5-5-videos](../repo/yihui-dev--awesome-opus5-5-videos.md) (`repo:yihui-dev/awesome-opus5-5-videos`): method:approve-style-frames-then-split-chapters-to-subagents-with-seam-checks provenance names 'yihui dev awesome opus5 5 videos'
