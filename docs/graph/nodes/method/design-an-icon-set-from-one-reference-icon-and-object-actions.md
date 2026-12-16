# Design an icon set from one reference icon and object actions

Method · `method:design-an-icon-set-from-one-reference-icon-and-object-actions`

Derive a consistent icon set from product code and one reference icon: map each feature to a real object whose hover motion is its own action, fix canvas and keylines, reuse one engine, and self-check at small size.

- Source: https://github.com/kubai087/kubai-icons/blob/3dc0263c3b179b67c679c5617d9163064d28c8d7/README.md
- First published 2026-11-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/kubai087/kubai-icons)
- Also called: animated svg icons, duotone icons, hover icons, icon set, line icons
- 'icon set' also names, in rank order: `skill:render-box-2d-sprite-tileset-and-ui-kit`
- 'line icons' also names, in rank order: `style:flat-vector`

## When to use

A product needs a family of feature icons in one style, static or with hover motion.

## Decide

Choose objects drawable from rectangles, circles and arcs seen front-on; replace any object misread at 24 px.

## Inputs

Product code or feature list, a reference icon, the style's kit.

## Method

Mine routes, settings and labels for the most-used features. Write object plus hover action per feature. Extract layers, colours, stroke, radii and motion timing from the reference. Assign each icon to one keyline shape on the fixed canvas. Draw with the kit's geometry, derive all colours from one brand colour, then run the self-check (renders at sizes, keyline overlays, colour count, motion inside canvas) and export SVG.

## Expected artifact

SVG icons (and hover JS) in one consistent style.

## Check

Self-check findings file and a 1x 16 or 24 px render reviewed for misreadings.

## Failure clue

An icon reads as a different object at small size, or motion leaves the canvas.

## Provenance

kubai087/kubai-icons PROMPT.md, SKILL.md, styles/*/SKILL.md

## Links

- part of [kubai-icons](../repo/kubai087--kubai-icons.md) (`repo:kubai087/kubai-icons`): method:design-an-icon-set-from-one-reference-icon-and-object-actions provenance names 'kubai087 kubai icons'
- uses [SVG](../format/svg.md) (`format:svg`): method:design-an-icon-set-from-one-reference-icon-and-object-actions method names 'svg'
