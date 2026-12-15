# Swap a prop across generated panels with two-reference edits

Method · `method:swap-a-prop-across-generated-panels-with-two-reference-edits`

Redesign a prop once as an edit of its hero image, then edit each existing panel with that panel as first reference and the new prop as second, using a fixed head, a per-panel placement line and a keep-everything tail.

- Source: https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/styles/manga-panels/demo/tools/gen_camswap.sh
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/lemomo-ai/lemo-opuscar)
- Also called: camswap, prop swap, redesign one object across shots

## When to use

A design change to one object must reach every already-approved panel without redrawing characters or framing.

## Decide

Edit instead of regenerate; describe the new object once and only its placement per panel.

## Inputs

Approved panels, the old hero prop image, the new design description.

## Method

Redraw the hero prop alone as an edit of the first one; for each panel showing the prop, send panel plus new hero, prompt = shared replace-only-this head + one line on how the prop is held and seen there + a tail listing everything that must stay (face, pose, crop, linework) and banning logos or letters; for close-ups state framing and scale or the edit pulls back.

## Expected artifact

Same panel set with only the prop changed.

## Check

Diff each new panel against its original outside the prop region; inspect close-ups for unintended zoom-out.

## Failure clue

Edits pull back to show the whole prop; fingers no longer hold it; brand marks appear.

## Provenance

lemo-opuscar styles/manga-panels/demo/prompts/_camswap*.txt, prod_hero_redesign.txt, tools/gen_camswap.sh

## Links

- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`): method:swap-a-prop-across-generated-panels-with-two-reference-edits provenance names 'lemo opuscar'
- uses [Chain image references to keep generated characters and props on model](chain-image-references-for-consistent-generated-characters-and-props.md) (`method:chain-image-references-for-consistent-generated-characters-and-props`): read in lemomo-ai/lemo-opuscar at 439b98af08b0: styles/manga-panels/demo/tools/gen_all.sh names 'style suffix'
