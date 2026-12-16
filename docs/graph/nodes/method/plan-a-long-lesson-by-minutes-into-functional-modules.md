# Plan a long lesson by minutes into functional modules

Method · `method:plan-a-long-lesson-by-minutes-into-functional-modules`

When a request names a sitting length, treat minutes as the planning quantity: split into modules that each owe a learner action, derive page count from minutes, budget narration per page, and split very long sittings into a series.

- Source: https://github.com/thu-maic/openmaic/blob/1e614b3d203abe1058fa049a56866b15d201429c/skills/agent-runtime/long-form-sitting/SKILL.md
- First published 2026-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/THU-MAIC/OpenMAIC)
- Also called: lesson length, long lecture plan, pages per minute

## When to use

A lesson request names 25 to 240 minutes.

## Decide

Under 25 minutes: default density. 25-120: one stage. Over 120: choose one stage or a series where several modules share a stage, and show the choice before building.

## Inputs

The stated minutes, topic, audience.

## Method

State the assumed minutes as an overridable decision; split into 4-12 modules named by what the learner can do (hook, build, practise, consolidate...); plan roughly 0.45 pages per minute; budget narration per page; carry what earlier pages established forward.

## Expected artifact

A module table with minutes, functions and page counts, then the built stage or series.

## Check

Sum of planned narration time matches the sitting; every module closes with a learner action.

## Failure clue

A sprint deck far shorter than the minutes, or a dozen pages claiming hours.

## Provenance

thu-maic/openmaic skills/agent-runtime/long-form-sitting/SKILL.md

## Links

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`): method:plan-a-long-lesson-by-minutes-into-functional-modules provenance names 'thu maic openmaic'
