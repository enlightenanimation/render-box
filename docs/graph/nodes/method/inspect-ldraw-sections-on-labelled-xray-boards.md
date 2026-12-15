# Inspect LDraw model sections on labelled x-ray boards

Method · `method:inspect-ldraw-sections-on-labelled-xray-boards`

Give an agent eyes on a brick model: list sections, render one in its parent with highlight and ghosting, then answer a specific question with stud maps, x-ray, cutaways or pivot poses laid out on one labelled mosaic.

- Source: https://github.com/anteloc/ldraw-nova/blob/4070dfeab438a75719a9777b49be52a38c654f2b/.agents/skills/ldraw-xray/SKILL.md
- First published 2026-09-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/anteloc/ldraw-nova)
- Also called: cutaway render, ldraw-xray, lego render board, stud map
- 'ldraw xray' also names, in rank order: `repo:anteloc/ldraw-nova`

## When to use

You need to see how a submodel is mounted, whether parts float, where a hinge axis is, or want visual evidence to hand over.

## Decide

Ask only for the views a question needs (each render costs seconds); treat contacts, collisions and axes as evidence, not proof; open the PNGs and look.

## Inputs

An .ldr/.mpd file, LeoCAD and the LDraw library; a selector (section, step, part, colour, ref) for what to show.

## Method

Run doctor; list sections; render an overview board (section in parent and alone); then one question-specific board: stud-map, xray from three sides, cutaway at given depths, or pivot with a fixed camera across angles using an axis proposed from coaxial pins; read notes and warnings in the JSON result.

## Expected artifact

panels/*.png, a mosaic.png board, a recipe.json that replays the board and a manifest with source hash.

## Check

Every command returns one JSON object with absolute paths and exit code 0; boards hold 2 to 12 labelled images; warnings report empty selections.

## Failure clue

Rendering all views blindly; claiming fit or motion from box-overlap candidates (they overestimate rotated parts).

## Provenance

anteloc/ldraw-nova .agents/skills/ldraw-xray/SKILL.md, inspection-boards, pivots-and-connections, render-views, recipes-and-python

## Links

- part of [ldraw-nova](../repo/anteloc--ldraw-nova.md) (`repo:anteloc/ldraw-nova`): method:inspect-ldraw-sections-on-labelled-xray-boards inputs names 'ldraw'
- requires [LeoCAD](../repo/leozide--leocad.md) (`repo:leozide/leocad`): method:inspect-ldraw-sections-on-labelled-xray-boards inputs names 'leocad'
- uses [LDraw](../format/ldraw.md) (`format:ldraw`): method:inspect-ldraw-sections-on-labelled-xray-boards inputs names 'ldraw'
- uses [PNG](../format/png.md) (`format:png`): method:inspect-ldraw-sections-on-labelled-xray-boards expected_artifact names 'png'
