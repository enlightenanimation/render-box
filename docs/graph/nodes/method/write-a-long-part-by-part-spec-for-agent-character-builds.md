# Give an agent a long part-by-part spec for a 3D character

Method · `method:write-a-long-part-by-part-spec-for-agent-character-builds`

For an agent building a character in Blender, a detailed spec naming every part, proportion, rig and motion requirement beats a short prompt; one test got a usable walking character versus a mannequin.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: long prompt blender character, spec prompt 3d

## When to use

An agent will model, rig and animate a character from a reference through code.

## Decide

Spend words on the spec (parts, sizes, topology, rig, foot contact) rather than relying on the model to infer them.

## Inputs

Reference images, a written spec of hundreds of words covering parts, proportions, materials, rig and animation constraints.

## Method

1. List body parts and accessories with sizes relative to height. 2. State rig and deformation requirements. 3. State motion requirements such as planted feet. 4. Let the agent build in stages and render checks between stages.

## Expected artifact

Rigged character whose walk keeps feet planted.

## Check

Foot-slide test: contact foot world position drifts under a small threshold during stance.

## Failure clue

A plain mannequin or sliding feet: the spec left parts or contact rules unstated.

## Provenance

saved reference (21-word vs 824-word prompt comparison)
