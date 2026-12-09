# Drive a 3D scene over MCP with revisioned batches and look before render

Method · `method:drive-a-3d-scene-over-mcp-with-revisioned-batches-and-look-before-render`

Agent loop for an MCP scene engine: read capability topics once, create from a JSON recipe, inspect, look at a PNG, apply small batches against the expected revision, checkpoint risky edits, never render an unseen scene.

- Source: https://github.com/codepawl/crucible/blob/182149234edad5b8a123f7a87917ce2d8ef95cbd/skills/build-crucible-scene/SKILL.md
- Also called: agent 3d modeling over mcp, crucible mcp, revisioned scene edits, scene_apply

## When to use

An agent builds or edits a 3D scene through tool calls rather than code.

## Decide

Optimistic concurrency on a scene revision plus visual review before any render job.

## Inputs

MCP scene server; recipe JSON (geometries, materials, nodes, camera, environment).

## Method

1) Ask capabilities for all needed topics in one call. 2) Create the scene from a recipe. 3) Inspect for node ids, bounds, diagnostics, revision. 4) Look (optionally labelled, several angles) and judge the image, not the lint. 5) Apply a small batch with expectedRevision; a stale revision fails whole. 6) Checkpoint before risky batches, restore to undo. 7) Export the recipe; dispose.

## Expected artifact

A saved scene recipe and preview images.

## Check

Each batch returns a new revision and a look that shows the intended change.

## Failure clue

Large blind batches, or render jobs submitted on an unseen scene.

## Provenance

https://github.com/codepawl/crucible/blob/182149234edad5b8a123f7a87917ce2d8ef95cbd/skills/build-crucible-scene/SKILL.md

## Links

- alternative to [Test an engine editor by scripted input and screenshots](drive-an-engine-editor-by-scripted-input-and-screenshots.md) (`method:drive-an-engine-editor-by-scripted-input-and-screenshots`): structured scene operations with revisions instead of input events
- part of [67.js](../repo/codepawl--67.js.md) (`repo:codepawl/67.js`)
- uses [three](../tool/three.md) (`tool:three`)

## Linked from

- [Agent modeling bench graded by measured geometry](../verifier/agent-modeling-bench-by-measured-geometry.md) (`verifier:agent-modeling-bench-by-measured-geometry`) verifies this
