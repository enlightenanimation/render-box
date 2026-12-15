# Assemble a game-capture edit from one timeline file

Method · `method:assemble-a-game-capture-edit-from-one-timeline-file`

For reels captured from a game or simulation: pin the build, then simulate, capture, write timeline.json, and finish the edit only from it; every gameplay event needing sound has a cue there.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/omh-show-reel/references/game-capture.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: gameplay reel, simulation capture edit, timeline.json
- 'timeline json' also names, in rank order: `method:drive-picture-and-procedural-sound-from-one-timeline-file`

## When to use

A short or reel made from engine playthroughs or a sandbox simulation.

## Decide

timeline.json is the single source of truth; decisions outside it do not exist.

## Inputs

Pinned engine/data build, captured footage, event list.

## Method

Record build ID, data revision and session; capture; map every event to a cue and title entry in the timeline; hold the edit while any sound-needing event lacks a cue; recapture rather than splice across builds.

## Expected artifact

Edit assembled from the timeline plus the pinned build record.

## Check

Every gameplay event with audio has a cue; build recorded matches the capture.

## Failure clue

Sound patched onto the finished edit; clips from two builds spliced.

## Provenance

rlaope/oh-my-hermes .claude/agent-skills/omh-show-reel/references/game-capture.md

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:assemble-a-game-capture-edit-from-one-timeline-file provenance names 'rlaope oh my hermes'
- uses [JSON](../format/json.md) (`format:json`): method:assemble-a-game-capture-edit-from-one-timeline-file summary names 'json'
