# Step a declarative headless world with queries, checkpoints and replayable runs

Method · `method:step-a-declarative-headless-world-with-queries-checkpoints-and-replayable-runs`

Describe a world and its systems as JSON, advance it tick by tick headless with timed actions, read state only through query descriptors against a published revision, and keep runs as checkpoints that can be replayed and compared.

- Source: https://github.com/siliconjungle/shapeshift-labs-ink-studio/blob/3f5b5d879dc37455867524953a4eafda1feb2f53/docs/adaptive-music.md
- First published 2026-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/siliconjungle/shapeshift-labs-ink-studio)
- Also called: deterministic simulation, headless world, replay run, sim verify, simulation checkpoint, world queries

## When to use

A simulation, game world or staged story must run without a renderer and be inspected, branched or replayed exactly.

## Decide

Keep world state declarative and reachable only through queries on a committed revision; record actions with ticks so any run can be re-verified.

## Inputs

World JSON (entities, systems, fields), action lists with ticks, query descriptors, optional checkpoint.

## Method

Load the world, apply each action at its tick, commit a revision per tick, answer queries from that revision only, and save checkpoints as content-addressed blocks. Declare each system's reads, emitted events and same-phase dependencies so steps can run on worker threads deterministically. Record a run file holding the start checkpoint and commands; verify it by replaying and comparing results.

## Expected artifact

Run recordings, checkpoints and query results per tick.

## Check

Replay a recorded run from its checkpoint and require identical query results; same result across different worker counts.

## Failure clue

A query reading uncommitted state, wall-clock use inside a system, an undeclared dependency causing order-sensitive results.

## Provenance

siliconjungle/shapeshift-labs-ink-studio docs/headless-worlds.md, docs/agent-decisions.md, examples/simulation-*/ @3f5b5d8

## Links

- part of [shapeshift-labs-ink-studio](../repo/siliconjungle--shapeshift-labs-ink-studio.md) (`repo:siliconjungle/shapeshift-labs-ink-studio`): method:step-a-declarative-headless-world-with-queries-checkpoints-and-replayable-runs provenance names 'siliconjungle shapeshift labs ink studio'
- uses [JSON](../format/json.md) (`format:json`): method:step-a-declarative-headless-world-with-queries-checkpoints-and-replayable-runs summary names 'json'

## Linked from

- [Search player input routes for the earliest reproducible staging failure](search-player-input-routes-for-the-earliest-reproducible-staging-failure.md) (`method:search-player-input-routes-for-the-earliest-reproducible-staging-failure`) uses this
