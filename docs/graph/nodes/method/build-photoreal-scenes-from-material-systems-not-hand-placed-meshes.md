# Build photoreal scenes from material systems, not hand-placed meshes

Method · `method:build-photoreal-scenes-from-material-systems-not-hand-placed-meshes`

Scene authoring workflow: references with written notes, real-scale blockout and fixed hero cameras, a weathering material system, many small coloured lights, atmosphere, eye-level clutter, then a ranked-difference review loop.

- Source: https://github.com/meshy-dev/threert/blob/127d7a4ab563bf6ea71d372011845701d70b9604/.claude/skills/threert-scene-authoring/references/review-and-performance.md
- First published 2026-11-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/meshy-dev/ThreeRT)
- Also called: photoreal street, scene authoring, three.js path tracing

## When to use

Building or upgrading an environment that must match photo references or an existing level.

## Decide

Get detail from systems (shared weathering, procedural windows, puddles, grime, LEDs, lights, fog) rather than unique meshes.

## Inputs

3-6 reference photos, a renderer with physically based materials.

## Method

Note per photo palette, materials, lights, atmosphere, clutter and camera; block out in metres (3.0-3.5 m floors, 2.2 m doors); fix 2-4 hero views at 1.6-1.7 m eye height and 35-55 degree fov; apply library materials; light; fog; props; render hero views offline and live; rank the three largest differences by frame area; fix; stop when the top three no longer change.

## Expected artifact

Scene bundle with hero renders beside references.

## Check

Side-by-side renders vs references with a top-3 difference list that has stabilised.

## Failure clue

Plastic CG walls, decal puddles, uniform lit windows, flat dark street, no depth cue.

## Provenance

github.com/meshy-dev/threert .claude/skills/threert-scene-authoring

## Links

- part of [ThreeRT](../repo/meshy-dev--threert.md) (`repo:meshy-dev/threert`): method:build-photoreal-scenes-from-material-systems-not-hand-placed-meshes provenance names 'meshy dev threert'
- uses [three](../tool/three.md) (`tool:three`): method:build-photoreal-scenes-from-material-systems-not-hand-placed-meshes method names 'three'
