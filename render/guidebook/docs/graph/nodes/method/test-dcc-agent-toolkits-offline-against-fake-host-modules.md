# Test DCC agent toolkits offline against fake host modules

Method · `method:test-dcc-agent-toolkits-offline-against-fake-host-modules`

Unit-test the scripts an agent runs inside 3ds Max, Maya, Blender, Unity or Roblox on plain CI by substituting fake host modules (for example a fake pymxs), keeping a smaller live lane that runs the real application.

- Source: https://github.com/scenario-labs/skills/tree/65cdc363ac004173c644c0758265946c1fcdef22
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: fake pymxs, mock bpy tests, offline DCC tests

## When to use

A skill ships helper scripts that run inside a commercial or heavy host application.

## Decide

Run logic and edge cases offline on every change; run the real host only in a dedicated lane.

## Inputs

Toolkit scripts, fake modules mimicking the host API surface used, synthetic fixtures.

## Method

Write fakes for the host modules; import the toolkit against them; test family imports, edge cases and payload shapes offline; keep live tests behind a separate workflow with the real binary.

## Expected artifact

An offline test suite plus a live lane.

## Check

Offline suite green on every PR; live lane green before release.

## Failure clue

Fakes drift from the real API, so offline passes while the live host fails.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/tests/scenario-3dsmax-expert/ ; tests/scenario-blender-expert/ ; .github/workflows/

## Links

- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:test-dcc-agent-toolkits-offline-against-fake-host-modules provenance names 'scenario labs skills'
