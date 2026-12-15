# Prepend a style anchor and fill per-slot image prompts

Method · `method:prepend-a-style-anchor-and-fill-per-slot-image-prompts`

Generate a page's image set from a three-layer prompt pack: one long style anchor prepended to every prompt, variable content slots, and per-slot composition templates, with each slot's size and aspect read from a manifest.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/design-templates/open-design-landing/assets/imagegen-prompts.md
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: image prompt pack, style anchor
- 'style anchor' also names, in rank order: `method:anchor-a-multi-part-production-to-an-agreed-style-file`, `method:assemble-image-prompts-from-a-fixed-style-anchor-and-slot-file`

## When to use

A website, deck or campaign needs several generated images that must look like one universe.

## Decide

Keep the universe in the anchor and vary only the slot content; sizes come from the manifest, not from the prompt.

## Inputs

Style anchor text, slot list with dimensions, per-slot content.

## Method

1) Write the anchor (use case, medium, scene, palette, light, constraints). 2) For each slot fill subject, motifs, accent and page role into its template. 3) Render at the manifest size. 4) Save as assets/<slot>.png.

## Expected artifact

One PNG per slot with consistent style.

## Check

Contact-sheet the set: palette and medium read as one family; each file's pixel size matches the manifest.

## Failure clue

Slots drift in style because the anchor was paraphrased per prompt.

## Provenance

nexu-io/open-design design-templates/open-design-landing/assets/imagegen-prompts.md and design-templates/image-poster/SKILL.md @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:prepend-a-style-anchor-and-fill-per-slot-image-prompts provenance names 'nexu io open design'
- uses [PNG](../format/png.md) (`format:png`): method:prepend-a-style-anchor-and-fill-per-slot-image-prompts method names 'png'

## Linked from

- [Generate an icon set from one approved style reference image](generate-an-icon-set-from-one-approved-style-reference-image.md) (`method:generate-an-icon-set-from-one-approved-style-reference-image`) alternative to this
