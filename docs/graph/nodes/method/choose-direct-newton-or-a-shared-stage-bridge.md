# Choose direct Newton or a shared-stage bridge for GPU physics

Method · `method:choose-direct-newton-or-a-shared-stage-bridge`

Pick the physics integration from who owns the scene: a standalone URDF or USD loop uses Newton directly; only an existing shared USD stage that must receive motion back justifies the bridge.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/physical-ai-physics-selection/evals/evals.json
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: Newton physics, USD physics, ovnewton, physics engine selection
- 'newton physics' also names, in rank order: `tool:newton-physics`
- 'ovnewton' also names, in rank order: `tool:newton-physics`
- 'usd physics' also names, in rank order: `tool:isaac-sim`

## When to use

Adding GPU rigid-body physics to a robot or scene pipeline.

## Decide

Preserve the requested engine; base the bridge choice on shared-stage integration, not on file format.

## Inputs

Robot or scene description (URDF/USD/MJCF), whether a live shared stage exists, viewer needs.

## Method

If no shared stage is involved, run Newton directly with its own importer and viewer; do not install a renderer just for physics. If a populated stage already exists and must consume drive edits and show results, use the bridge after confirming field coverage for the release, and leave stepping ownership with the application.

## Expected artifact

A physics loop wired to the right owner of scene state.

## Check

Motion appears in the intended stage or viewer; no extra runtime installed.

## Failure clue

Bridge chosen only because the input is a USD file.

## Provenance

NVIDIA/skills skills/physical-ai-physics-selection/evals/evals.json @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:choose-direct-newton-or-a-shared-stage-bridge provenance names 'nvidia skills'
- uses [Newton](../tool/newton-physics.md) (`tool:newton-physics`): method:choose-direct-newton-or-a-shared-stage-bridge summary names 'newton'
