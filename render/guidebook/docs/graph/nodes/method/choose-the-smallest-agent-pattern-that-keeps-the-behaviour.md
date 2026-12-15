# Choose the smallest agent pattern that keeps the behaviour

Method · `method:choose-the-smallest-agent-pattern-that-keeps-the-behaviour`

Pick between a plain agent, a harness agent (todos, modes, memory, approvals, skills, shell, compaction), an explicit workflow, a declarative YAML definition or an evaluation setup by what correctness actually needs, then read only that path's reference.

- Source: https://github.com/microsoft/agent-framework/blob/f862651e605ec254eb2387b2ddfff46343235a29/skills/agent-framework-builder-python/SKILL.md
- First published 2025-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/microsoft/agent-framework)
- Also called: agent framework builder, agent pattern selection, harness agent, plain agent vs workflow

## When to use

Starting or changing an LLM agent application and unsure how much orchestration it needs.

## Decide

One actor with tools and sessions: plain agent. Needs an operating loop (todos, approvals, memory, background agents, compaction): harness agent. Explicit stages, routing, parallelism, checkpoints or human input decide correctness: workflow. Config must be the source of truth: declarative file.

## Inputs

Existing project, language and installed packages; the behaviour that must hold.

## Method

Inspect the project and versions; choose the simplest matching row; settle only design questions that change the implementation; load that one reference; implement the smallest coherent change; run the narrowest validation that exercises it; check current APIs rather than remembered preview syntax.

## Expected artifact

A minimal agent or workflow plus one validation run that exercises the chosen path.

## Check

The narrow validation passes; no unused orchestration layer was added.

## Failure clue

A workflow graph built for a single-actor task; code written from stale preview-era API memory.

## Provenance

microsoft/agent-framework skills/agent-framework-builder-python/SKILL.md and -dotnet/SKILL.md

## Links

- part of [agent-framework](../repo/microsoft--agent-framework.md) (`repo:microsoft/agent-framework`): method:choose-the-smallest-agent-pattern-that-keeps-the-behaviour provenance names 'microsoft agent framework'
