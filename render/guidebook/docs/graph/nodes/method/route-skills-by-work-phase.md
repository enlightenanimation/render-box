# Route a skill collection by phase of work

Method · `method:route-skills-by-work-phase`

A router skill maps every skill in a collection to a work phase (decide, spec, plan, build, debug, fan-out, research, media, analyse) and walks a decision tree so the agent neither forgets a skill nor uses one in the wrong phase.

- Source: https://github.com/lichamnesia/lich-skills/blob/ebbc355b6db90b445649efba9a58022d049c9ee2/skills/skills-map/SKILL.md
- First published 2026-04-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/LichAmnesia/lich-skills)
- Also called: skill router, skills map, which skill to use
- 'skill router' also names, in rank order: `method:route-requests-to-a-skill-catalog-by-relevance-gate`, `method:route-a-pixel-art-brief-to-the-narrowest-skill-and-map-vibes-to-settings`

## When to use

An agent has many skills and keeps forgetting or misusing them.

## Decide

Pick the skill by phase first, then by task.

## Inputs

The list of skills and their triggers.

## Method

Write a table of skill to phase; write a short decision tree from the user's intent to a phase and then a skill; load the router at task start and whenever selection is unclear.

## Expected artifact

A router SKILL.md with a phase table and decision tree.

## Check

Replay past tasks and check the router picks the skill a person would.

## Failure clue

Skills that never fire; two skills fighting over one phase.

## Provenance

https://github.com/lichamnesia/lich-skills/blob/main/skills/skills-map/SKILL.md

## Links

- part of [lich-skills](../repo/lichamnesia--lich-skills.md) (`repo:lichamnesia/lich-skills`): method:route-skills-by-work-phase provenance names 'lichamnesia lich skills'
