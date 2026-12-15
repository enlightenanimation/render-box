# Drive a failing check to green with smallest-diff rounds and a cap

Method · `method:build-until-pass`

A bounded loop: run the project's check command, read the first failure, apply the smallest fix, re-run; green means exit code 0, and a hard attempt cap makes the agent stop instead of thrashing.

- Source: https://github.com/lichamnesia/lich-skills/blob/ebbc355b6db90b445649efba9a58022d049c9ee2/skills/build-until-pass/SKILL.md
- First published 2026-04-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/LichAmnesia/lich-skills)
- Also called: fix until green, run until pass, self-correcting build loop

## When to use

A build, typecheck, lint or test command fails and the agent should fix it without a human relaying errors.

## Decide

Trust only the exit code; fix one failure per round; stop at the cap and report.

## Inputs

The check command, the repository, an attempt cap.

## Method

Run the check and capture output; take the first error; make the smallest change addressing it; re-run; repeat until exit 0 or the cap; never rewrite broadly between checks; report the final command output.

## Expected artifact

A green check run or a capped report naming the remaining failure.

## Check

Exit code 0 of the same command; diff size per round stays small.

## Failure clue

Large speculative rewrites, declaring success without a run, the same error recurring across rounds.

## Provenance

https://github.com/lichamnesia/lich-skills/blob/main/skills/build-until-pass/SKILL.md

## Links

- part of [lich-skills](../repo/lichamnesia--lich-skills.md) (`repo:lichamnesia/lich-skills`): method:build-until-pass provenance names 'lichamnesia lich skills'
