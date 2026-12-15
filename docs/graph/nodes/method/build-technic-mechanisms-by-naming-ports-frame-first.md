# Build brick Technic mechanisms by naming ports, frame first

Method · `method:build-technic-mechanisms-by-naming-ports-frame-first`

For beams, pins, axles and gears: lay out shaft lines and gear pairs on the stud grid, build the frame with two-hole joints, then shafts with retainers, gears at exact mesh distances, wheels, cladding last; parts join by named holes.

- Source: https://github.com/anteloc/ldraw-nova/blob/4070dfeab438a75719a9777b49be52a38c654f2b/.agents/skills/ldraw-nova/technic/SKILL.md
- First published 2026-09-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/anteloc/ldraw-nova)
- Also called: gear train, ldraw mechanism, lego technic, technic chassis
- 'gear train' also names, in rank order: `system:custom-mechanism-actuator-and-home-built-robot`

## When to use

A brief involves a chassis, gearbox, steering, suspension, engine or any linkage in Technic parts.

## Decide

Use port-named joins instead of coordinates; one pin per joint only for intended hinges; put mirrored sub-assemblies in their own section placed twice with a mirror flag.

## Inputs

Brief with silhouette, main dimensions in studs, load paths and body attachment points; part port metadata (hole-N, grip-N, shaft).

## Method

Write down dimensions and load paths; frame first with two holes per rigid joint or triangles; insert axles through round holes with a bush or keyed part on each side; place gears at mesh distances; pivots on frictionless pins; add wheels, panels and hoses last; declare mechanism contracts and let the technic checks verify them in the built pose.

## Expected artifact

A Technic MPD whose sections pass the technic.* checks and whose declared mechanism contracts hold.

## Check

Technic checks pass (no unretained axles, correct mesh); pivot boards show the moving part rotating about the proposed axis.

## Failure clue

Body built before skeleton leaves no room for joints; single-pin joints that should be rigid; checks claim nothing about motion, so motion must be shown with pivot boards.

## Provenance

anteloc/ldraw-nova .agents/skills/ldraw-nova/technic/SKILL.md and its engines, transmissions, suspension-steering, lifts-and-linkages, ports-and-contracts, motion-studies subskills

## Links

- part of [ldraw-nova](../repo/anteloc--ldraw-nova.md) (`repo:anteloc/ldraw-nova`): method:build-technic-mechanisms-by-naming-ports-frame-first provenance names 'anteloc ldraw nova'
- uses [LDraw](../format/ldraw.md) (`format:ldraw`): method:build-technic-mechanisms-by-naming-ports-frame-first expected_artifact names 'mpd'
