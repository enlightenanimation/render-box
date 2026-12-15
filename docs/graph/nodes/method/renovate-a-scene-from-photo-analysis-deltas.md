# Renovate a scene from photo analysis deltas

Method · `method:renovate-a-scene-from-photo-analysis-deltas`

Analyse each photo of the current room and each reference photo into walls, fixtures and dimensions, compare the two analyses into concrete deltas, and apply one minimal patch, never inventing dimensions.

- Source: https://github.com/pascalorg/editor/blob/a0760e52f2de55944202a1d5e43e2fe1ba66b71a/packages/mcp/src/prompts/renovation-from-photos.ts
- First published 2025-10-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pascalorg/editor)
- Also called: photo to floor plan, reference image delta, renovation agent

## When to use

A renovation is requested from photos of the existing space plus inspiration images.

## Decide

Take every dimension from the analysis output; change only what moves the scene toward the goal.

## Inputs

Current-state photos or floor plan image; reference photos; renovation goals.

## Method

Run the floor-plan or room-photo analysis on each current photo and each reference. List deltas (materials, fixtures, layout). Emit one patch with the minimum changes. Verify and report.

## Expected artifact

An updated scene plus the delta list.

## Check

Every dimension used appears in an analysis result; unrelated nodes unchanged.

## Failure clue

Invented measurements; reference style applied to rooms outside the goal.

## Provenance

pascalorg/editor packages/mcp/src/prompts/renovation-from-photos.ts @a0760e52

## Links

- part of [Pascal Editor](../repo/pascalorg--editor.md) (`repo:pascalorg/editor`): method:renovate-a-scene-from-photo-analysis-deltas provenance names 'pascalorg editor'
