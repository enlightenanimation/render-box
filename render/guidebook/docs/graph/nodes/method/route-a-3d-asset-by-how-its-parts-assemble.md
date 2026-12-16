# Route a 3D asset by how its parts assemble

Method · `method:route-a-3d-asset-by-how-its-parts-assemble`

Decide code-spec, asset pack or image-to-3D generation by the subject's assembly topology, not by how hard-surfaced it sounds.

- Source: https://github.com/OpenDCAI/GameFactory-3A/blob/7a066e580d9d801379b317933861e9de53c3af03/agent_skills/asset_qa/3d_object/SKILL.md
- First published 2026-07-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/OpenDCAI/GameFactory-3A)
- Also called: asset routing, code asset vs generate, procedural vs image-to-3d

## When to use

A pipeline needs a 3D prop or character and could write it as code, download it, or generate it.

## Decide

Composed parts joined by adjacency (rifle, car) -> code spec; layers on a host (armour on a body) -> generate the host, state the layers; one inseparable surface (face, tree, creature) -> generate whole; an existing CC0 model -> download. Cheapest applicable route wins; ambiguous subjects are declined, not guessed.

## Inputs

subject description, asset role, triangle budget by role, optional concept image

## Method

Classify topology (composed / nested / surface) with a registry of domain claimants. For code routes state facing, real height and named parts as glTF nodes. When mixing, generate only shapes no formula gives (a grip's swell) and state anything with an exact dimension or that must move separately (a wheel, a scope tube). Fit generated parts by one uniform scale, declare their long axis and let a gate check the placed vertices; re-check axes after any regeneration.

## Expected artifact

GLB with named nodes, recorded route, topology, facing provenance (spec / spec+generated / heuristic)

## Check

Triangle count under the role budget; orientation gate on declared long axes; five-view review sheet.

## Failure clue

A generated part far over budget for a shape a lathe states exactly; a regenerated part rotated 180 degrees; a composed character taking many correction rounds.

## Provenance

https://github.com/OpenDCAI/GameFactory-3A@7a066e580d9d agent_skills/asset_qa/3d_object/SKILL.md

## Links

- part of [GameFactory-3A](../repo/opendcai--gamefactory-3a.md) (`repo:opendcai/gamefactory-3a`): method:route-a-3d-asset-by-how-its-parts-assemble provenance names 'opendcai gamefactory 3a'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:route-a-3d-asset-by-how-its-parts-assemble expected_artifact names 'glb'
- uses [blender](../tool/blender.md) (`tool:blender`): read in opendcai/gamefactory-3a at 7a066e580d9d: agent_skills/asset_qa/3d_object/SKILL.md names 'blender'

## Linked from

- [Five-view review of a generated game mesh](../verifier/five-view-generated-mesh-review.md) (`verifier:five-view-generated-mesh-review`) verifies this
