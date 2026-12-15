# Tune a skill document from scored agent rollouts

Method · `method:tune-a-skill-document-from-scored-agent-rollouts`

Treat a skill file as trainable: run scored task rollouts, record each weak spot with its score, edit the doc to name the substitute rather than only ban, and keep epochs with controlled A/B results.

- Source: https://github.com/ffroliva/gflow-cli/blob/4e1821b303ce87f7408ff015fcd91421fb1e6816/scripts/dev/skillopt/README.md
- First published 2026-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/ffroliva/gflow-cli)
- Also called: skill eval tasks, skill optimisation, skillopt
- 'skill optimisation' also names, in rank order: `method:evolve-agent-skills-under-constraint-gates`

## When to use

Agents using a skill repeatedly choose a wrong command, flag or model.

## Decide

A fix names what to do instead; bans alone are not enough.

## Inputs

Skill file, a set of scored tasks with expected answers, a cheap evaluation model.

## Method

Write tasks with question, context and expected verdict; run rollouts; list failures in the skill header; edit; rerun the same tasks against a control; bump the epoch.

## Expected artifact

A versioned skill with recorded weak spots and before/after scores.

## Check

Controlled A/B on the same model shows the targeted task score rising.

## Failure clue

The doc bans a choice in two places, names no alternative, and agents still pick it.

## Provenance

https://github.com/ffroliva/gflow-cli plugins/gflow/skills/video-production/SKILL.md header; skills/workflow/tasks.json

## Links

- part of [gflow-cli](../repo/ffroliva--gflow-cli.md) (`repo:ffroliva/gflow-cli`): method:tune-a-skill-document-from-scored-agent-rollouts provenance names 'ffroliva gflow cli'
