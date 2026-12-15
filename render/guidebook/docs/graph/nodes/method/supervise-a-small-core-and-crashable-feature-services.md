# Supervise a small core and crashable feature services

Method · `method:supervise-a-small-core-and-crashable-feature-services`

Run many agents from a daemon split into a master that only supervises, a small secure core (agents, terminals, transcripts, turns) and services in separate processes that may fail; services read the core through one API.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/cli/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: agent daemon architecture, harnessd, supervisor

## When to use

A host must keep agent sessions alive while features change.

## Decide

Put nothing in the core that can live as a service; inject all OS access so decisions are unit-testable.

## Inputs

Feature list, process model.

## Method

Master: start, watch, restart, no network; core modules via factories with explicit deps; each service starts with the core API and ports, declares its requests; architecture test forbids forbidden imports.

## Expected artifact

Daemon with isolated services.

## Check

Killing a service leaves sessions running; architecture spec passes.

## Failure clue

A service importing core internals, master crashing on network error.

## Provenance

github.com/autonomous-ai/openharness cli/AGENTS.md

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:supervise-a-small-core-and-crashable-feature-services provenance names 'autonomous ai openharness'
