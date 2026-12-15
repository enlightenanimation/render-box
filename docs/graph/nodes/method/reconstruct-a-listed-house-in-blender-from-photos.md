# Reconstruct a listed house in Blender from its photos

Method · `method:reconstruct-a-listed-house-in-blender-from-photos`

Recover cameras from listing photos, build walls, openings, stairs and fixtures from measured anchors, label inferred dimensions, then match each reference view with materials and lights, rendering small CPU templates before full Cycles jobs.

- Source: https://github.com/yunfanye/openhouse-3d/blob/b6e5d9b40b9f1d2c12775d8fd5e6a370897cb907/README.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/yunfanye/openhouse-3d)
- Also called: archviz blender, house from photos, listing photo reconstruction, real estate 3d

## When to use

A real house must be rebuilt in 3D from listing photographs for stills and a walkthrough.

## Decide

Plan geometry and permanent fixtures follow photo evidence; inferred sizes are labelled; check every reference view, not only the hero.

## Inputs

Listing photos, known measurements, house folder.

## Method

Recover camera and scale from measured anchors; block out the plan and roof; add openings, stairs and fixtures; stage soft goods and vegetation; set materials and lighting; compare renders against each photo; fix the largest structural mismatch first; render one full-scene Cycles job per GPU and never resume frames after a settings change.

## Expected artifact

A Blender scene, matched stills and a walkthrough film.

## Check

Side-by-side comparison per reference photo; the detail checklist passes.

## Failure clue

Rooms enlarged to match wide-angle photos, wrong rear roof, floating fixtures, resumed frames mixing settings.

## Provenance

yunfanye/openhouse-3d AGENTS.md, docs/{lessons,realism,production}.md

## Links

- part of [OpenHouse 3D](../repo/yunfanye--openhouse-3d.md) (`repo:yunfanye/openhouse-3d`): method:reconstruct-a-listed-house-in-blender-from-photos provenance names 'yunfanye openhouse 3d'
- uses [blender](../tool/blender.md) (`tool:blender`): method:reconstruct-a-listed-house-in-blender-from-photos expected_artifact names 'blender'

## Linked from

- [Photoreal house reconstruction detail checklist](../verifier/photoreal-house-reconstruction-detail-checklist.md) (`verifier:photoreal-house-reconstruction-detail-checklist`) verifies this
