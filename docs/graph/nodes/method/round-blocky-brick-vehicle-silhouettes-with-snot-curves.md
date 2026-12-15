# Round blocky brick vehicle silhouettes with sideways-mounted curves

Method · `method:round-blocky-brick-vehicle-silhouettes-with-snot-curves`

Mandatory silhouette pass for any brick-built vehicle: render the outline from front, side and top, replace straight-edged bricks with curved slopes and wedges seated on side studs where the subject is round, and keep before/after boards.

- Source: https://github.com/anteloc/ldraw-nova/blob/4070dfeab438a75719a9777b49be52a38c654f2b/.agents/skills/ldraw-nova/design-models/SKILL.md
- First published 2026-09-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/anteloc/ldraw-nova)
- Also called: SNOT, lego vehicle shaping, silhouette pass, studs not on top

## When to use

A brick-built car, plane, ship or spacecraft reads as a stack of boxes.

## Decide

Soften only edges the real subject has rounded; mount curves on supports with side studs (brackets, side-stud bricks) by naming the stud and socket; leave deliberate square edges and say which.

## Inputs

A model that builds and passes checks; the SNOT support table with stud faces and indices.

## Method

Fix axes and datum per family (road, hull floor, nose floor); render front, right and top views into a 'before' mosaic; pick supports with side studs; seat curved bricks, triple-curved wedges or inverted curves on those studs; cover exposed side studs; rebuild, render the same views into an 'after' mosaic; report rounded and kept edges.

## Expected artifact

Updated model plus silhouette-before and silhouette-after mosaic boards.

## Check

Side-by-side boards show the outline closer to the subject; build checks still pass with no exposed side studs warnings.

## Failure clue

Curves placed by rotation only and floating; mirrored or stretched parts; exposed side studs on show surfaces.

## Provenance

anteloc/ldraw-nova .agents/skills/ldraw-nova/design-models/SKILL.md and snot-construction/SKILL.md

## Links

- part of [ldraw-nova](../repo/anteloc--ldraw-nova.md) (`repo:anteloc/ldraw-nova`): method:round-blocky-brick-vehicle-silhouettes-with-snot-curves provenance names 'anteloc ldraw nova'
- uses [LDraw](../format/ldraw.md) (`format:ldraw`): method:round-blocky-brick-vehicle-silhouettes-with-snot-curves provenance names 'ldraw'
