# Reverse-engineer a brand motion into a seekable study

Method · `method:reverse-engineer-a-brand-motion-into-a-seekable-study`

Record a reference brand film as a config of timed stages, objects, motion rules, transfer notes and admitted unknowns, then redraw it as a canvas scene with a pure renderAt(t).

- Source: https://github.com/nexu-io/opengame/blob/fc53426b337effa58685e84f65fc3cda859370d3/library/templates/catalog/README.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: brand film breakdown, motion catalog, motion study, reference reveal, renderAt, seekable demo

## When to use

You want to learn and reuse how a specific launch or brand film moves, without copying its media.

## Decide

Keep observation (stages, rules) separate from transfer (how to apply it to another brand) and list what was not recovered (fonts, audio sync, original easing).

## Inputs

A reference film, its palette, the on-screen copy you can measure.

## Method

Write a data file holding mode, title, palette, a stage list with start seconds and labels, the objects on screen, three or so motion rules, transfer notes and an unknowns list. Draw the scene in a canvas script whose only entry is renderAt(seconds) and setParams(values); a small bridge answers seek and params messages from a host page so any frame can be captured on demand. Pick a cover time for the still.

## Expected artifact

A folder of data.js, scene.js, a shared bridge and clip/sequence HTML that renders any second deterministically.

## Check

Seek to each stage start and the cover time and compare against the reference stills; repeated seeks to the same time give identical frames.

## Failure clue

Scene state that depends on wall-clock or previous frames (seek gives a different picture); unknowns presented as recovered facts.

## Provenance

nexu-io/opengame library/templates/catalog/motion-*/source/demos (286 studies, pin c8dd9739)

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:reverse-engineer-a-brand-motion-into-a-seekable-study provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
