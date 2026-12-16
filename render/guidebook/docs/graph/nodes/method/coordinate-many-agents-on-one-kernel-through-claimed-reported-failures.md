# Coordinate many agents on one kernel through claimed, reported failures

Method · `method:coordinate-many-agents-on-one-kernel-through-claimed-reported-failures`

Many agents share a geometry kernel: each claims one reported failure in priority order, builds on existing work, keeps one implementation per job, and changes a golden only with a written derivation.

- Source: https://github.com/tangency-labs/solidcraft/blob/3ccfe251c9463648fb1b5e9bd82434a1770e7d87/solidcore/AGENTS.md
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/tangency-labs/solidcraft)
- Also called: agent contribution workflow, babysit pr, full stop pr, multi-agent repo rules
- 'babysit pr' also names, in rank order: `method:stay-with-a-change-until-checks-reviews-and-production-are-clean`

## When to use

Many coding agents work on the same kernel or engine at once and keep fixing imaginary bugs or duplicating each other.

## Decide

Work only on reported failures (urgent red goldens first, then help-wanted, then rig failures); one implementation per kernel job; valid input never becomes a refusal; no new fix flags.

## Inputs

issue tracker with labels, a goldens suite of expected values, CI, the layer rules

## Method

Before choosing work, check assignee, in-progress label and open pull requests; claim the issue. Search for the existing implementation and improve it rather than writing a second. Put geometry maths in the kernel layer only. Change an expected value only with a derivation. Run the fast local check, push in batches, wait with one watcher per pull request, fix real findings, stop when green and never merge yourself; take over stalled claims only after 72 hours and a comment.

## Expected artifact

a ready, green pull request tied to a claimed reported issue

## Check

goldens job green; no duplicate implementation of the job; changed expectations carry a derivation

## Failure clue

pull requests for defects no user reaches; two implementations of one intersection or fit; refreshed golden hashes to make a check pass

## Provenance

tangency-labs/solidcraft@3ccfe251c9 solidcore/AGENTS.md; tangency-labs/solidcraft@3ccfe251c9 AGENTS.md; tangency-labs/solidcraft@3ccfe251c9 .agents/skills/solidcraft-kernel-rules/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 .agents/skills/solidcraft-layers/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 .agents/skills/solidcraft-tests/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 .agents/skills/solidcraft-full-stop/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 .agents/skills/solidcraft-babysit-pr/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 .agents/skills/solidcraft-takeover/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 .agents/skills/solidcraft-modernize/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 .agents/skills/solidcraft-contributing/SKILL.md

## Links

- part of [SolidCraft](../repo/tangency-labs--solidcraft.md) (`repo:tangency-labs/solidcraft`): method:coordinate-many-agents-on-one-kernel-through-claimed-reported-failures provenance names 'tangency labs solidcraft'
