# Layer agent skills as shared, service, helper, persona and recipe skills

Method · `method:layer-agent-skills-as-shared-service-helper-persona-and-recipe`

Organise a tool's agent skills in tiers: one shared reference (auth, flags, safety), one generated skill per service, helper skills for frequent single actions, persona skills that bundle services, and short recipe skills of numbered commands.

- Source: https://github.com/googleworkspace/cli/blob/8e945eed02a8230af122ec6247cc218d28c1f1ce/docs/skills.md
- First published 2026-03-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/googleworkspace/cli)
- Also called: generated skills, persona skills, recipe skills, skill family

## When to use

Publishing many agent skills for one CLI or API.

## Decide

Put cross-cutting rules once in the shared skill; recipes and personas declare which skills they require.

## Inputs

CLI surface, common tasks.

## Method

Write the shared skill; generate service skills from the API; add helper skills for the top actions; write personas listing required skills; write recipes as 3-6 steps.

## Expected artifact

A skills folder with tiered skills and metadata of requirements.

## Check

Every recipe's required skills exist; shared safety rules are not repeated.

## Failure clue

Per-service skills drift from the CLI flags.

## Provenance

https://github.com/googleworkspace/cli/blob/8e945eed02a8230af122ec6247cc218d28c1f1ce/skills/gws-shared/SKILL.md; https://github.com/googleworkspace/cli/blob/8e945eed02a8230af122ec6247cc218d28c1f1ce/docs/skills.md

## Links

- part of [Google Workspace CLI](../repo/googleworkspace--cli.md) (`repo:googleworkspace/cli`): method:layer-agent-skills-as-shared-service-helper-persona-and-recipe trigger names 'cli'
