# Approve a low-resolution draft take, then finalize that same take

Method · `method:approve-a-cheap-draft-take-then-finalize-that-exact-take`

When a video model has no seed, render takes as cheap 480p drafts, pick one, and call the provider's finalize on that draft so the 1080p output is the same performance; drafting only pays when several takes are discarded.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-seedance-drafts/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: 480p preview finalize 1080p, cheap preview takes, draft then final

## When to use

Several takes of a shot must be compared before paying for the final, on a model that supports draft completion.

## Decide

Draft when you expect to discard takes; render directly when you will keep the first, since draft plus completion costs at least a direct full render.

## Inputs

Shot payload, number of takes, price quotes for draft, completion and direct render.

## Method

Price draft, completion and direct render; if more than one take is planned, render all as drafts; review and rank them; finalize only the chosen draft id. Never re-run the payload at full resolution or upscale the draft, which yields a different or softer take.

## Expected artifact

One full-resolution clip identical in performance to the approved draft.

## Check

Final matches the draft frame for frame apart from resolution; spend is below N direct renders.

## Failure clue

Final shows different motion than the approved draft, meaning the payload was re-run instead of finalized.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-seedance-drafts/SKILL.md

## Links

- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:approve-a-cheap-draft-take-then-finalize-that-exact-take provenance names 'scenario labs skills'
