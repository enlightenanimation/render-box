# Package a motion recipe with a manifest, input schema and deterministic shot plan

Method · `method:package-a-motion-recipe-with-manifest-schema-and-deterministic-shot-plan`

Ship a reusable film recipe as a folder: MOTION.md for motion, DESIGN.md for look, an input schema, presets, a hashed manifest and a script that prints a shot plan from a preset without rendering.

- Source: https://github.com/nexu-io/openmotion/blob/7b923c4a8fd6176c15906c49ec31f05b5ea561ac/packages/motion-package/examples/product-story/README.md
- First published 2026-05-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/openmotion)
- Also called: MOTION.md, motion package, recipe package, shot plan
- 'motion md' also names, in rank order: `method:adapt-a-motion-design-package-preserving-timing`, `method:recreate-a-reference-video-as-an-editable-motion-project-from-a-timed-decision-table`
- 'motion package' also names, in rank order: `method:adapt-a-motion-design-package-preserving-timing`

## When to use

A story shape (promise, evidence, action) should be reused across products or topics by agents in any engine.

## Decide

Separate motion rules, visual design, required materials and inputs; validate inputs before any rendering.

## Inputs

MOTION.md, DESIGN.md, inputs schema, presets, material requirements.

## Method

Write MOTION.md (scenes, timing, reveals) referencing an independent DESIGN.md. Declare inputs in a JSON schema with lengths and required fields. Provide presets for different subjects. A plan script validates a preset (required, unknown, length, blank text) and prints the JSON shot plan. A manifest lists every file with its hash. Agents read the package, list missing materials, then build in their chosen engine.

## Expected artifact

A portable package folder and, per preset, a printed JSON shot plan.

## Check

Plan script passes for every preset; manifest hashes match files; schema rejects bad inputs.

## Failure clue

A preset that passes the schema but carries a real-product claim with no evidence image.

## Provenance

nexu-io/openmotion packages/motion-package/examples/product-story

## Links

- part of [OpenMotion](../repo/nexu-io--openmotion.md) (`repo:nexu-io/openmotion`): method:package-a-motion-recipe-with-manifest-schema-and-deterministic-shot-plan provenance names 'nexu io openmotion'
- uses [JSON](../format/json.md) (`format:json`): method:package-a-motion-recipe-with-manifest-schema-and-deterministic-shot-plan method names 'json'
