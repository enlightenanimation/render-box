# Route agent reading through a checked knowledge catalog

Method · `method:route-agent-reading-through-a-checked-knowledge-catalog`

Keep domain knowledge as local files indexed by a hash-checked catalog; a CLI scans for changed or unrouted files and returns a bounded reading pack per workflow, so the agent loads only what the task needs.

- Source: https://github.com/jangtrinh/design-os-3d-blender/blob/0805b60822e51cf01a7ad76672dcf973db614c99/.agents/skills/blender-knowledge-workbench/SKILL.md
- First published 2026-09-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/jangtrinh/design-os-3d-blender)
- Also called: knowledge catalog scan, knowledge router, reading pack

## When to use

An agent works from a large local knowledge base that changes over time.

## Decide

Load three foundation files, then one routed pack; one-hop hints, never recursive loads.

## Inputs

Knowledge folder, catalog file, workflow ids.

## Method

Scan for added, changed and removed files against the last publication receipt; route or defer each with a reason; validate; publish routes; at task start list workflows and fetch the route pack for one.

## Expected artifact

A catalog with routes and a per-task reading list.

## Check

Scan reports no unrouted or stale entries; the pack fits a stated token budget.

## Failure clue

The agent recalls API facts from memory instead of the routed file; packs balloon from recursive loading.

## Provenance

jangtrinh/design-os-3d-blender .agents/skills/blender-knowledge-workbench/SKILL.md and references/knowledge-to-workflow.md

## Links

- part of [design-os-3d-blender](../repo/jangtrinh--design-os-3d-blender.md) (`repo:jangtrinh/design-os-3d-blender`): method:route-agent-reading-through-a-checked-knowledge-catalog provenance names 'jangtrinh design os 3d blender'
