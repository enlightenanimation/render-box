# Art director, modeler, reviewer loop for generated 3D assets

Method · `method:art-director-modeler-reviewer-loop-for-generated-3d-assets`

Three agent roles: one writes a checkable spec, one gets a model (catalog first, then generate), one renders it and judges images and geometry facts against the spec; a failure returns to the spec once, at most two rounds.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/examples/metagpt-3d-studio/README.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: self-correcting 3d, vision review loop

## When to use

Generating a set of 3D assets where quality varies and a human cannot review each.

## Decide

Cap the loop at two iterations and make the spec list checkable features and faults to reject.

## Inputs

One-line brief, catalog and generation tools, renderer, vision model.

## Method

Director turns brief into subject, checkable features and faults to reject plus a search query; modeler searches then generates and polls; reviewer renders views, reads triangle and material facts, and writes pass or fail with the specific fault; on fail the director rewrites the spec once.

## Expected artifact

GLB URL, viewer link and a review record per asset.

## Check

Review cites a named feature or fault; rerun reviewer on the final asset agrees.

## Failure clue

Endless regeneration or vague reviews that never name a fault.

## Provenance

repo:nirholas/three.ws examples/metagpt-3d-studio/README.md; public/cookbook/self-correcting-3d/

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:art-director-modeler-reviewer-loop-for-generated-3d-assets provenance names 'nirholas three ws'
- uses [Search a CC0 asset catalog before generating a 3D model](search-a-cc0-asset-catalog-before-generating-a-3d-model.md) (`method:search-a-cc0-asset-catalog-before-generating-a-3d-model`): method:art-director-modeler-reviewer-loop-for-generated-3d-assets summary names 'catalog first'
- uses [GLB asset budget gate](../verifier/glb-asset-budget-gate.md) (`verifier:glb-asset-budget-gate`): read in nirholas/three.ws at 3c76d2481b49: docs/cookbook/asset-quality-gate.md names 'asset gate'
