# Compress every subagent prompt into a short brief before spawning

Method · `method:compress-subagent-briefs`

Subagents share no prompt cache, so each re-reads its whole prompt; write a brief of about 200 words naming goal, inputs by path and the expected output instead of handing over full context.

- Source: https://github.com/lichamnesia/lich-skills/blob/ebbc355b6db90b445649efba9a58022d049c9ee2/skills/subagent-brief/SKILL.md
- First published 2026-04-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/LichAmnesia/lich-skills)
- Also called: agent prompt budget, fan-out cost, subagent brief

## When to use

About to spawn one or many subagents, especially with long files or parallel copies.

## Decide

Pass paths and a goal, not file contents; spawn fewer agents.

## Inputs

The task, file paths, expected output format.

## Method

State the goal, constraints, files to read by path, what is already ruled out and the output shape in about 200 words; estimate token cost times agent count before a fan-out.

## Expected artifact

A short brief per subagent.

## Check

Brief length and total spawned tokens stay within a budget.

## Failure clue

A fan-out that burns the day's quota; subagents re-deriving context.

## Provenance

https://github.com/lichamnesia/lich-skills/blob/main/skills/subagent-brief/SKILL.md

## Links

- part of [lich-skills](../repo/lichamnesia--lich-skills.md) (`repo:lichamnesia/lich-skills`): method:compress-subagent-briefs provenance names 'lichamnesia lich skills'
