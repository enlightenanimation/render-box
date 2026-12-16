# Plan, price and order generated assets before spending

Method · `method:quote-and-plan-generated-assets-before-spending`

Write concept, full asset list with exact prompts, model per asset by capability and calibrated cost, get approval, then generate in an order where later assets anchor on earlier ones and log every prompt.

- Source: https://github.com/Moh4696/open-3d-skills/blob/abb53d2322de84e18c644c4fb43bbddd2cb6ca7e/skills/motion-assets/SKILL.md
- First published 2026-10-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/Moh4696/open-3d-skills)
- Also called: ai asset cost, asset plan, generation budget

## When to use

A site or film needs many paid image and video generations.

## Decide

Choose models by capability (start/end frames, loops, alpha needs); calibrate prices with one still and one clip rather than memory.

## Inputs

concept, page roles, sizes, budget

## Method

Plan; calibrate cost; approve; generate keyframes first in one style; generate clips between them; score loops and find loop points; paste original pixels back into outpaints; recover failed jobs; log prompts so the set can be rebuilt.

## Expected artifact

asset set with prompt log and costs

## Check

Loop score passes; spent within approved total.

## Failure clue

Quoting prices from memory; outpainted centres drifting from the original.

## Provenance

https://github.com/Moh4696/open-3d-skills@abb53d2322de skills/motion-assets/SKILL.md

## Links

- part of [Open 3D Skills](../repo/moh4696--open-3d-skills.md) (`repo:moh4696/open-3d-skills`): method:quote-and-plan-generated-assets-before-spending provenance names 'moh4696 open 3d skills'
