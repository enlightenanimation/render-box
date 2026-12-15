# Generate an icon set from one approved style reference image

Method · `method:generate-an-icon-set-from-one-approved-style-reference-image`

Keep one approved icon as the style reference and a fixed style block; for each new icon change only the subject fields (name, action, objects, composition), attach the reference, and design for legibility at the real slot size.

- Source: https://github.com/julian-adv/openmmo/blob/9a16506ea5479fc0ca5bf3b51b06383ab5f55d29/doc/assets/skill-icon-prompts.md
- First published 2025-08-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/Julian-adv/OpenMMO)
- Also called: hotbar icon, icon style reference, skill icon prompts

## When to use

A game or UI needs many icons that look like one set.

## Decide

Attach the reference for brush and light only and forbid copying its subject; state the display size in the prompt.

## Inputs

Approved reference icon, fixed style text, per-icon subject fields.

## Method

1) Approve one icon. 2) Freeze the style paragraph. 3) For each icon fill subject fields. 4) Generate with the reference attached. 5) Review at 36-40 px; simplify strokes if unreadable. 6) Record prompt, tool and date.

## Expected artifact

Icons in one style plus stored prompts.

## Check

Downscale to slot size beside the reference; shapes read and style matches.

## Failure clue

New icons copy the reference subject; fine strokes vanish at slot size.

## Provenance

julian-adv/openmmo doc/assets/skill-icon-prompts.md and *-icon-prompt.txt

## Links

- alternative to [Prepend a style anchor and fill per-slot image prompts](prepend-a-style-anchor-and-fill-per-slot-image-prompts.md) (`method:prepend-a-style-anchor-and-fill-per-slot-image-prompts`): anchors the style with an attached approved image as well as text
- part of [OpenMMO](../repo/julian-adv--openmmo.md) (`repo:julian-adv/openmmo`): method:generate-an-icon-set-from-one-approved-style-reference-image provenance names 'julian adv openmmo'
