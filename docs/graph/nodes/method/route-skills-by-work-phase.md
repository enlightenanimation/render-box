# Route a skill collection by phase of work

Method · `method:route-skills-by-work-phase`

A router skill maps every skill in a collection to a work phase (decide, spec, plan, build, debug, fan-out, research, media, analyse) and walks a decision tree so the agent neither forgets a skill nor uses one in the wrong phase.

- Source: https://github.com/lichamnesia/lich-skills/blob/main/skills/skills-map/SKILL.md
- Also called: skill router, skills map, which skill to use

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

- part of [lich-skills](../repo/lichamnesia--lich-skills.md) (`repo:lichamnesia/lich-skills`)
