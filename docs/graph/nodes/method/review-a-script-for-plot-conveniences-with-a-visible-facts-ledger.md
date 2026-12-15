# Review a script for plot conveniences with a visible-facts ledger

Method · `method:review-a-script-for-plot-conveniences-with-a-visible-facts-ledger`

An independent reviewer lists every fact anyone can see and since when, what each character knows, then flags lines where the plot depends on someone missing the obvious, a surprise about something always visible, convenient timing or coincidence; output is a fixed JSON schema.

- Source: https://github.com/hyant4/roblox-blender-animation-skill/blob/cdda4a93701b76996e1253ab2b6fdead9c32805f/.agents/skills/roblox-animation-skill/references/en/script-review-prompt.md
- First published 2026-11-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/Hyant4/Roblox-Blender-Animation-Skill)
- Also called: idiot plot check, plot hole check, script review prompt, story logic judge

## When to use

A generated script for a short animated film must be checked before stills and camera work.

## Decide

The reviewer is not the author and judges story logic only; every flag cites a line and the ledger entry it contradicts.

## Inputs

Story bible (optional), the script, delivery language.

## Method

1) Build the visible-facts list: fact, who can see it, since when. 2) Build the knowledge list per character or crowd. 3) Walk each dialogue and action line against both lists. 4) Flag missed-obvious, fake surprises, convenient timing, coincidences, broken setups. 5) Return one JSON object per the schema, no surrounding text; the writer revises and the check repeats.

## Expected artifact

A JSON review with ledger and flagged lines.

## Check

Schema-valid JSON; each flag points to a line and a ledger entry.

## Failure clue

Reviewer rewrites the story; flags without line references; prose around the JSON.

## Provenance

https://github.com/Hyant4/Roblox-Blender-Animation-Skill/tree/cdda4a93701b76996e1253ab2b6fdead9c32805f/.agents/skills/roblox-animation-skill/references/en/script-review-prompt.md

## Links

- part of [Roblox-Blender-Animation-Skill](../repo/hyant4--roblox-blender-animation-skill.md) (`repo:hyant4/roblox-blender-animation-skill`): method:review-a-script-for-plot-conveniences-with-a-visible-facts-ledger provenance names 'hyant4 roblox blender animation skill'
