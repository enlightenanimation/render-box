# Assemble a game-capture edit from one timeline file

Method · `method:assemble-a-game-capture-edit-from-one-timeline-file`

For reels captured from a game or simulation: pin the build, then simulate, capture, write timeline.json, and finish the edit only from it; every gameplay event needing sound has a cue there.

- Also called: gameplay reel, simulation capture edit, timeline.json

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

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`)
- uses [JSON](../format/json.md) (`format:json`)
