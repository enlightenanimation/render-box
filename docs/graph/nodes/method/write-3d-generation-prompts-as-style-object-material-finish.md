# Write 3D generation prompts as style, object, material, finish

Method · `method:write-3d-generation-prompts-as-style-object-material-finish`

Text-to-3D prompts work best as one object described by style, specific features, material and finish; describe shape first since colour may be lost.

- Source: repo:nirholas/three.ws docs/tutorials/prompts-for-3d.md
- Also called: 3d prompt recipe, text to 3d prompt

## When to use

Writing prompts for a text-to-3D generator.

## Decide

One object per prompt; spend words on silhouette and material, not scene.

## Inputs

Subject idea.

## Method

Write [style] [object with specifics], [material], [finish]; for mascots give pose, proportions and key features first; avoid backgrounds and multiple objects.

## Expected artifact

A short single-object prompt.

## Check

Generate and check the silhouette from three views matches the named features.

## Failure clue

Mushy or merged geometry from scene-like prompts.

## Provenance

repo:nirholas/three.ws docs/tutorials/prompts-for-3d.md; packages/readme-3d/prompts/generate-mascot-avatar.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`)
