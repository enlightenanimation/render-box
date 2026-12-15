# Generate a product image set with identity anchors and a fidelity lock

Method · `method:generate-a-product-image-set-with-identity-anchors-and-a-fidelity-lock`

From a reference product photo, list the identity anchors (shape, colours, logo, materials), plan a three-slot shot set, and write each prompt with a fidelity lock that forbids changing the anchors, then record every output in a manifest and gallery.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/skills/ecommerce-image-workflow/SKILL.md
- Licence: Apache-2.0
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: ecommerce images, product shots, reference product fidelity

## When to use

A shop needs hero, context and detail images of one real product from its photo.

## Decide

Reference-product mode only when a real product image exists; otherwise this is concept art, not product photography.

## Inputs

Product photo(s), product facts, target channels.

## Method

1) Confirm reference mode. 2) Extract identity anchors. 3) Plan three slots (hero, lifestyle, detail). 4) Compose prompts with a fidelity-lock block naming the anchors. 5) Dispatch through the media command. 6) Write image-manifest.json and a gallery page.

## Expected artifact

Three images plus a manifest tying each to its prompt and reference.

## Check

Compare each output with the reference: logo, proportions and colours unchanged.

## Failure clue

Logo redrawn, packaging text invented, colour drift between slots.

## Provenance

nexu-io/open-design skills/ecommerce-image-workflow/SKILL.md @cfd8c4f

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:generate-a-product-image-set-with-identity-anchors-and-a-fidelity-lock provenance names 'nexu io open design'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [Label image roles in multi-image edit prompts](label-image-roles-in-multi-image-edit-prompts.md) (`method:label-image-roles-in-multi-image-edit-prompts`): read in nexu-io/open-design at cfd8c4fa3a1e: skills/ecommerce-image-workflow/SKILL.md names 'image roles'
