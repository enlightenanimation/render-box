# Direct Blender asset work through a routed specialist skill pack over MCP

Method · `method:direct-blender-asset-work-through-a-routed-specialist-skill-pack-over-mcp`

A director skill parses the request (purpose, platform, style, animation, export), writes a production brief, routes to specialist skills by request signal, then executes every step through Blender MCP with a scene query and viewport screenshot after each phase.

- Source: https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/blender-director/SKILL.md
- First published 2026-07-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/arjun988/blender-skills)
- Also called: blender director, blender mcp skills, skill routing blender, technical art director agent
- 'blender mcp skills' also names, in rank order: `repo:roble3/cc-blender-skill`

## When to use

An agent receives any multi-discipline Blender request (prop, environment, character, export) with Blender reachable through MCP.

## Decide

Pick one primary specialist from the request signal and only the supporting skills it names; execute through MCP, never narrate UI steps.

## Inputs

User request, optional reference image, target engine/platform, Blender MCP connection.

## Method

Answer the analysis table (asset tier, target, platform, style, animation, export format). Write a brief with polycount and texture budgets before touching the scene. Query the scene first (objects, poly counts, collections) so nothing is assumed empty. Create a COL_ collection hierarchy and use SM_/MAT_/T_ prefixes. Run the universal pipeline in order (reference, scale with a 1.8 m human proxy, primary then secondary shapes, silhouette review at 45 degree turns, topology, UVs, materials, optimisation, rig/anim if needed, collision, export). Prefer dedicated MCP tools; use bpy code for modifiers, UVs and batch renames, saving the .blend before each code run. Screenshot after camera, material and lighting phases and report object names and counts.

## Expected artifact

A named, collection-organised .blend plus an exported asset and a validation report.

## Check

Run the validation checklist and, for reference tasks, the visual-match checklist; every phase has a screenshot and a scene-stat readout.

## Failure clue

Agent describes clicks instead of calling tools; generic names like SM_Thing; micro-greebles added before silhouette is fixed.

## Provenance

https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/blender-director/SKILL.md; https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/references/asset-pipeline.md

## Links

- part of [blender-skills (arjun988)](../repo/arjun988--blender-skills.md) (`repo:arjun988/blender-skills`): method:direct-blender-asset-work-through-a-routed-specialist-skill-pack-over-mcp provenance names 'arjun988 blender skills'
- requires [blender](../tool/blender.md) (`tool:blender`): method:direct-blender-asset-work-through-a-routed-specialist-skill-pack-over-mcp inputs names 'blender'
- uses [blender-mcp](../repo/ahujasid--mcp-for-blender.md) (`repo:ahujasid/mcp-for-blender`): method:direct-blender-asset-work-through-a-routed-specialist-skill-pack-over-mcp summary names 'blender mcp'

## Linked from

- [Blender asset QA ship verdict with required screenshot angles](../verifier/blender-asset-qa-ship-verdict-with-required-angles.md) (`verifier:blender-asset-qa-ship-verdict-with-required-angles`) verifies this
