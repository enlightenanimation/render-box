# Build a pop-up papercraft scrollytelling diorama

Method · `method:build-a-pop-up-papercraft-scrollytelling-diorama`

Turn illustrated cutouts into layered cardstock pieces in three.js, open them with hinge mechanisms timed to scroll inside a calibrated camera frustum, add tilt-shift and paper foley, and fold everything flat without clipping.

- Source: https://github.com/raymondbuilt/papercraft-scrollytelling/blob/4d11a6696e3075ab8da5bdf8f167d9431978ceb7/skills/papercraft-scrollytelling/SKILL.md
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/Raymondbuilt/papercraft-scrollytelling)
- Also called: pop-up book, scrollytelling, three.js diorama
- 'pop up book' also names, in rank order: `style:paper-collage-clay-and-stop-motion/pop-up-book`, `method:papercraft-pop-up-diorama-style`, `repo:giabaojs/folio-popup-book`
- 'scrollytelling' also names, in rank order: `skill:render-box-interactive-piece`, `method:turn-a-long-story-into-a-scroll-driven-page-with-one-renderer`, `method:draw-a-scroll-story-as-a-pure-function-of-scroll-position`
- 'three js diorama' also names, in rank order: `method:build-a-rotatable-threejs-diorama-behind-look-and-sourcing-gates`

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

- part of [papercraft-scrollytelling](../repo/raymondbuilt--papercraft-scrollytelling.md) (`repo:raymondbuilt/papercraft-scrollytelling`): method:build-a-pop-up-papercraft-scrollytelling-diorama provenance names 'raymondbuilt papercraft scrollytelling'
- uses [three](../tool/three.md) (`tool:three`): method:build-a-pop-up-papercraft-scrollytelling-diorama summary names 'three'
