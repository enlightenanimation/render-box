# Search player input routes for the earliest reproducible staging failure

Method · `method:search-player-input-routes-for-the-earliest-reproducible-staging-failure`

Give a search the player's gated actions and the staging checks that matter; it steps the native simulation one tick at a time and saves, per check, the earliest failing route as a replayable run file.

- Source: https://github.com/siliconjungle/shapeshift-labs-ink-studio/blob/3f5b5d879dc37455867524953a4eafda1feb2f53/docs/staging-route-search.md
- First published 2026-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/siliconjungle/shapeshift-labs-ink-studio)
- Also called: earliest failure, fuzz player inputs, playtest search, route search, staging search

## When to use

An interactive scene or game beat might break (unseen event, blocked route, off-camera action) under some order of player inputs.

## Decide

Search bounded tick horizons with at most one decision per tick and gated actions rather than random play; keep only the earliest reproducible failure per check.

## Inputs

World, starting checkpoint, a horizon (within 600 ticks), up to 32 actions with tick windows and query gates, a list of checks.

## Method

Write the plan with actions (id, commands, optional window, gate sampling a query on the previous committed tick) and checks. Expand routes breadth-first from the checkpoint, stop a route at a terminal outcome, evaluate checks each tick, and when a check fails save a run file with the start checkpoint and every command to reach it. Re-verify each finding by replay.

## Expected artifact

report.json with failing ticks, inputs and evidence, plus one run recording per found check.

## Check

Each saved recording replays to the same failure with the verifier; rerunning the search reproduces the same earliest ticks.

## Failure clue

Gates reading the current rather than previous tick, a horizon too short to reach the failure, checks that never fire because their field is missing.

## Provenance

siliconjungle/shapeshift-labs-ink-studio docs/staging-route-search.md, examples/staging-route-search/ @3f5b5d8

## Links

- part of [shapeshift-labs-ink-studio](../repo/siliconjungle--shapeshift-labs-ink-studio.md) (`repo:siliconjungle/shapeshift-labs-ink-studio`): method:search-player-input-routes-for-the-earliest-reproducible-staging-failure provenance names 'siliconjungle shapeshift labs ink studio'
- uses [Step a declarative headless world with queries, checkpoints and replayable runs](step-a-declarative-headless-world-with-queries-checkpoints-and-replayable-runs.md) (`method:step-a-declarative-headless-world-with-queries-checkpoints-and-replayable-runs`): read in siliconjungle/shapeshift-labs-ink-studio at 3f5b5d879dc3: docs/acoustic-queries.md names 'headless world'
