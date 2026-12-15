# Search a CC0 asset catalog before generating a 3D model

Method · `method:search-a-cc0-asset-catalog-before-generating-a-3d-model`

When an agent needs a prop, character or motion, query a free licensed catalog with a short noun phrase first and generate only when nothing fits or the user wants something custom.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/gemini/three-ws/GEMINI.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: catalog first, reuse before generate

## When to use

An agent is asked for a 3D model, character or animation clip.

## Decide

Reuse an existing CC0 asset when one fits; generation costs time and quota.

## Inputs

Request, kind (object, character, animation), catalog search tool.

## Method

Search with a short noun phrase and kind, limit five; inspect fits; fetch the source file and embed code; otherwise generate (object, rigged avatar, or rig an existing mesh) and wait on the job.

## Expected artifact

GLB or motion clip URL with licence.

## Check

Confirm licence field is CC0 and the asset loads in the target engine.

## Failure clue

Paid generation spent on a common object the catalog already had.

## Provenance

repo:nirholas/three.ws integrations/gemini/three-ws/GEMINI.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:search-a-cc0-asset-catalog-before-generating-a-3d-model provenance names 'nirholas three ws'

## Linked from

- [Art director, modeler, reviewer loop for generated 3D assets](art-director-modeler-reviewer-loop-for-generated-3d-assets.md) (`method:art-director-modeler-reviewer-loop-for-generated-3d-assets`) uses this
- [Pull library assets with their licence and provenance](pull-library-assets-with-their-licence-and-provenance.md) (`method:pull-library-assets-with-their-licence-and-provenance`) alternative to this
