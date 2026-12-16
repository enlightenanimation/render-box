# Hand-write SVG slides, then convert to native PPTX

Method · `method:hand-write-svg-slides-then-convert-to-native-pptx`

Routed deck workflow: a strategist plans, an image step supplies pictures, an executor writes each slide as SVG, and tools convert it to editable DrawingML PPTX.

- Source: https://github.com/hugohe3/ppt-master/blob/f2f03da8f81bea8eec6ab680809fcf106cb20041/AGENTS.md
- First published 2025-12-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/hugohe3/ppt-master)
- Also called: editable deck generation, ppt master, svg to pptx
- 'ppt master' also names, in rank order: `repo:hugohe3/ppt-master`

## When to use

Generating, rebuilding or templating a presentation that must stay editable.

## Decide

Pick one route (generate, template, edit native) and one runtime (default staged or quick) before any step.

## Inputs

Source material, brand or template, image sources.

## Method

Run the route selector; in the default route plan the deck, confirm, generate images, then have the executor write SVG per page under the visual rules and convert to native shapes, charts and text; check structure and render.

## Expected artifact

A native PPTX plus the SVG pages it came from.

## Check

Converted slides keep text as text and charts as charts; render matches the SVG.

## Failure clue

Mixing two routes; SVG features (filter with clip-path) that the converter cannot map.

## Provenance

skills/ppt-master/SKILL.md and AGENTS.md, hugohe3/ppt-master@f2f03da8

## Links

- implements [PowerPoint deck](../format/pptx.md) (`format:pptx`): method:hand-write-svg-slides-then-convert-to-native-pptx summary names 'pptx'
- part of [ppt-master](../repo/hugohe3--ppt-master.md) (`repo:hugohe3/ppt-master`): method:hand-write-svg-slides-then-convert-to-native-pptx provenance names 'hugohe3 ppt master'
- uses [SVG](../format/svg.md) (`format:svg`): method:hand-write-svg-slides-then-convert-to-native-pptx summary names 'svg'

## Linked from

- [Author a slide deck as one SVG per slide in a canvas bundle](author-a-slide-deck-as-one-svg-per-slide-in-a-canvas-bundle.md) (`method:author-a-slide-deck-as-one-svg-per-slide-in-a-canvas-bundle`) alternative to this
- [Author office documents through a routed skill and render pages to check](author-office-documents-through-a-routed-skill-and-render-pages-to-check.md) (`method:author-office-documents-through-a-routed-skill-and-render-pages-to-check`) alternative to this
