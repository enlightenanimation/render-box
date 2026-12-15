# Route Blender work through one core skill

Method · `method:route-blender-work-through-a-core-skill`

Start every Blender task in a core skill that routes to a specialist skill and fixes how code runs: live through an MCP execute call or headless through a run-in-Blender wrapper, with version-safe lookups and a verification step.

- Source: https://github.com/el4cteo/blender-skills/blob/6a3a46fe136f07a00f27ac961d6cb3762057e7a0/skills/blender-core/SKILL.md
- Licence: MIT
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/EL4CTEO/blender-skills)
- Also called: blender core, bpy headless, run scripts don't read

## When to use

An agent receives any Blender, bpy, .blend or 3D asset request.

## Decide

Pick the specialist skill from a task table; run bundled scripts by their documented flags instead of reading their source.

## Inputs

Task description, Blender 5.2+ (live session or CLI).

## Method

Route by table (modelling, UV, materials, rigging, animation, export, rendering, environments, effects); run code live or headless; use context overrides and locale-safe node lookup; discover enums instead of guessing; finish with the asset QA gate.

## Expected artifact

Changed .blend or exported asset plus QA output.

## Check

QA gate passes; scripts exit cleanly headless.

## Failure clue

Hard-coded node names that break in another UI language; 4.x API calls on 5.x.

## Provenance

el4cteo/blender-skills skills/blender-core/SKILL.md, AGENTS.md

## Links

- part of [blender-skills (EL4CTEO)](../repo/el4cteo--blender-skills.md) (`repo:el4cteo/blender-skills`): method:route-blender-work-through-a-core-skill provenance names 'el4cteo blender skills'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- requires [blender](../tool/blender.md) (`tool:blender`): method:route-blender-work-through-a-core-skill inputs names 'blender'
