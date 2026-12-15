# Author a slide deck as one SVG per slide in a canvas bundle

Method · `method:author-a-slide-deck-as-one-svg-per-slide-in-a-canvas-bundle`

Build a presentation as a folder bundle with a JSON manifest that lists slide documents, each a 16:9 SVG, and validate every SVG after each structural change.

- Source: https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/skills/slides/SKILL.md
- First published 2021-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/gridaco/grida)
- Also called: canvas bundle, dotcanvas, pitch deck svg, svg slides

## When to use

An agent must produce a deck or an infinite-canvas board of references and generated images.

## Decide

Linear talk: slides mode with SVG pages; spatial board: canvas mode with placed documents; never HTML or markdown slides there.

## Inputs

Slide outline, assets.

## Method

Create the bundle folder and manifest; write one SVG per slide with a fixed viewBox; register each in the manifest in order; parse and check dimensions after every edit.

## Expected artifact

A .canvas bundle with manifest and SVG slides.

## Check

Each SVG parses, has the intended viewBox and visible content; manifest order matches the outline.

## Failure clue

A slide authored as HTML does not show up.

## Provenance

https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/skills/slides/SKILL.md; https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/skills/dotcanvas/SKILL.md; https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/skills/svg/SKILL.md

## Links

- alternative to [Hand-write SVG slides, then convert to native PPTX](hand-write-svg-slides-then-convert-to-native-pptx.md) (`method:hand-write-svg-slides-then-convert-to-native-pptx`): both write slides as SVG; this one keeps SVG as the deck format
- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:author-a-slide-deck-as-one-svg-per-slide-in-a-canvas-bundle provenance names 'gridaco grida'
- uses [SVG](../format/svg.md) (`format:svg`): method:author-a-slide-deck-as-one-svg-per-slide-in-a-canvas-bundle summary names 'svg'
