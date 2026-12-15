# Generate a hard-surface reference kit: turnaround first, then edited detail sheets

Method · `method:generate-a-hard-surface-reference-kit-turnaround-first-then-edited-detail-sheets`

Describe each machine with real dimensions, parts and wear; generate a six-view turnaround first, then make orthographic, detail and close-up sheets as image edits of it so all sheets show one design.

- Source: https://github.com/apekshik/anymachine/blob/d7b9bbdba880cad7ea654f561956b08ac1252d23/hardsurface/rig2_blender/kit/aircraft/helicopter/sheets/heli_close5_gear.png.prompt.txt
- First published 2026-11-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/apekshik/anymachine)
- Also called: close-up sheet, modelling reference, reference sheet prompt, turnaround sheet
- 'reference sheet prompt' also names, in rank order: `method:compile-a-multi-view-character-sheet-prompt-from-a-view-state`
- 'turnaround sheet' also names, in rank order: `method:write-a-3d-ready-subject-prompt-for-image-to-3d`, `style:anime/model-sheet-and-line-art`, `method:character-turnaround-sheet`

## When to use

A 3D modeller or agent needs accurate references for a machine that has no real photographs.

## Decide

Invent a generic design (not a real product); the turnaround is the parent and all other sheets are edits of it.

## Inputs

Object description with dimensions, part list, paint and condition; an image model with edit mode; a 16:9 sheet size.

## Method

Generate the six-view turnaround; edit it into an orthographic sheet; edit it into detail and close-up grids (e.g. 3x2 photos) naming the parts to show; save each prompt beside its image.

## Expected artifact

A set of sheets per object with matching design and scale.

## Check

Compare parts across sheets: counts, positions and proportions agree with the turnaround.

## Failure clue

Close-up sheets invent parts absent from the turnaround because they were generated from text alone.

## Provenance

https://github.com/apekshik/anymachine hardsurface/rig2_blender/kit/sheets/*.prompt.txt

## Links

- alternative to [Lock a turnaround sheet before 3D or video generation](lock-a-turnaround-sheet-before-generating-3d.md) (`method:lock-a-turnaround-sheet-before-generating-3d`): adds metric dimensions, condition text and a fixed edit chain of detail sheets from the turnaround
- part of [AnyMachine](../repo/apekshik--anymachine.md) (`repo:apekshik/anymachine`): method:generate-a-hard-surface-reference-kit-turnaround-first-then-edited-detail-sheets provenance names 'apekshik anymachine'
