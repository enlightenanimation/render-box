# Build a pop-up papercraft scrollytelling diorama

Method · `method:build-a-pop-up-papercraft-scrollytelling-diorama`

Turn illustrated cutouts into layered cardstock pieces in three.js, open them with hinge mechanisms timed to scroll inside a calibrated camera frustum, add tilt-shift and paper foley, and fold everything flat without clipping.

- Source: https://github.com/raymondbuilt/papercraft-scrollytelling
- Also called: papercraft, pop-up book, scrollytelling, three.js diorama

## When to use

A storybook-like scrolling web page needs physical paper pop-up scenes.

## Decide

Generate cutouts on a magenta chroma background with a fixed style suffix; separate rotating discs from static stands; layer folded pieces by height.

## Inputs

Cutout PNG/WebP illustrations; act structure.

## Method

Generate cutouts with the fixed style suffix and chroma key; extrude to layered cardstock; choose mechanisms (wave hinge, gate fold, volvelle, pull tab, walker); set open distance inside the visible ground span; add tilt-shift post and procedural paper sounds; test fold-flat.

## Expected artifact

A scrolling web diorama.

## Check

Pieces visibly flat before popping inside the frame top third; no ground clipping or z-fighting when folded.

## Failure clue

Hinges opening off-screen; straight seams between acts.

## Provenance

raymondbuilt/papercraft-scrollytelling skills/papercraft-scrollytelling/SKILL.md, prompts/asset-sheet-guide.md

## Links

- part of [papercraft-scrollytelling](../repo/raymondbuilt--papercraft-scrollytelling.md) (`repo:raymondbuilt/papercraft-scrollytelling`)
- requires [three](../tool/three.md) (`tool:three`)
