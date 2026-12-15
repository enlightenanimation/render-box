# Build an architecture scene by phased atomic patches, then verify

Method · `method:build-an-architecture-scene-by-phased-atomic-patches-then-verify`

An agent edits a building scene graph through semantic tools, sends each phase's many edits as one ordered atomic patch, respects parent invariants (walls under levels, openings under walls), checkpoints milestones and runs a scene verifier before returning the editor link.

- Source: https://github.com/pascalorg/editor/blob/a0760e52f2de55944202a1d5e43e2fe1ba66b71a/packages/mcp/src/prompts/from-brief.ts
- First published 2025-10-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pascalorg/editor)
- Also called: BIM agent, apply_patch, floor plan agent, pascal editor mcp

## When to use

An agent must create or change a building, floor plan or room through an editor's MCP tools.

## Decide

Prefer semantic construction tools; use raw graph patches only for edits no tool expresses, batched per phase; bind a persistent scene before mutating.

## Inputs

Brief; bound project and scene; node schemas; realistic default dimensions.

## Method

Bind or create a project and load the scene. Build in phases: site and building, levels, story shells, rooms, openings, roof, furnishing, landscaping. Within a phase send all graph edits in one patch in a stable order where later ops can reference ids made earlier. Keep units in metres and dimensions realistic. Save checkpoints only at milestones. Run the scene verifier, fix its issues, then return the editor URL the tool reports.

## Expected artifact

A saved scene with a clean verifier report and its editor URL.

## Check

Verifier reports no issues; every door and window sits under a wall; per-story walls instead of stretched lower walls.

## Failure clue

Mutations applied to an unbound in-memory scene; one-op loops paying a snapshot each; items placed under the site node.

## Provenance

pascalorg/editor packages/mcp/src/prompts/from-brief.ts, scene-guidance.ts, skills/pascal-3d/SKILL.md @a0760e52

## Links

- part of [Pascal Editor](../repo/pascalorg--editor.md) (`repo:pascalorg/editor`): method:build-an-architecture-scene-by-phased-atomic-patches-then-verify summary names 'editor'
