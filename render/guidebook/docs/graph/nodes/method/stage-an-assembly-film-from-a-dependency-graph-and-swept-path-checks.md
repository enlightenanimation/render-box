# Stage an assembly film from a dependency graph and swept-path checks

Method · `method:stage-an-assembly-film-from-a-dependency-graph-and-swept-path-checks`

For an assembly or exploded-view animation, list every physical unit, order installs by a receiver-first dependency graph, stage waiting parts apart, and test each arrival path through time against installed parts before batch rendering.

- Source: https://github.com/jangtrinh/design-os-3d-blender/blob/0805b60822e51cf01a7ad76672dcf973db614c99/.claude/skills/blender-agent-core/references/assembly-sequences.md
- First published 2026-09-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/jangtrinh/design-os-3d-blender)
- Also called: assembly sequence animation, exploded view film, swept path collision

## When to use

An assembly, disassembly or exploded-view product film of separate parts.

## Decide

Keep the approved source scene immutable; preserve the chosen camera language; hold the camera while parts install unless asked otherwise.

## Inputs

Source scene revision, part list with purchased and printed units, final transforms.

## Method

Write a contract (revision, sequence, camera, blockers); build a unit manifest with reversible final transforms; draw the dependency graph receiver to hardware to mating unit to retention to wiring to covers; lay out waiting subassemblies with gaps from real envelopes; sweep each arrival frame by frame against installed parts; render a short animatic of the riskiest interval; freeze a render manifest; then batch.

## Expected artifact

Contract, unit manifest, dependency graph, swept-path report, animatic, frozen render manifest.

## Check

Swept-path report shows no interpenetration in transit; first and last poses framed; parts seat at recorded final transforms.

## Failure clue

Endpoints pass but parts overlap mid-motion; a receiver is hidden when its part arrives.

## Provenance

jangtrinh/design-os-3d-blender .claude/skills/blender-agent-core/references/assembly-sequences.md

## Links

- part of [design-os-3d-blender](../repo/jangtrinh--design-os-3d-blender.md) (`repo:jangtrinh/design-os-3d-blender`): method:stage-an-assembly-film-from-a-dependency-graph-and-swept-path-checks provenance names 'jangtrinh design os 3d blender'
- uses [blender](../tool/blender.md) (`tool:blender`): method:stage-an-assembly-film-from-a-dependency-graph-and-swept-path-checks provenance names 'blender'
