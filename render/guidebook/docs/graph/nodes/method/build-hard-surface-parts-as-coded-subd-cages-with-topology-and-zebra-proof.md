# Build hard-surface parts as coded subdivision cages with topology and zebra proof

Method · `method:build-hard-surface-parts-as-coded-subd-cages-with-topology-and-zebra-proof`

Make hulls, fuselages and housings as code-built Catmull-Clark cages: loft matched sections, add openings and junctions from a pattern kit (circle in grid, fillets, density steps), never boolean or remesh.

- Source: https://github.com/felixbfx/mulecreate/blob/08f350a9997759779aa5483f9fb7f1d400b70c4b/AI_HANDBOOK.md
- First published 2026-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/felixbfx/MuleCreate)
- Also called: catmull clark cage, subd topology, zebra stripes

## When to use

A builder must produce clean subdivision surfaces for hard-surface parts.

## Decide

Use a pattern where one fits; otherwise extend the kit with a tested pattern, or declare a rule break and use the fallback (remesh organic blends, bevel small parts).

## Inputs

Part sections, openings, the subd pattern kit.

## Method

Loft sections with matched counts; add one patch per opening or junction; run topology check (all quads, poles valence 3 or 5 only, off visible curvature); render zebra stripes; fix kinks in the cage.

## Expected artifact

Subdivision cage meshes and zebra proof sheets.

## Check

TOPO PASS printed; zebra stripes smooth on surfaces meant to be smooth.

## Failure clue

Booleans or remesh on the subdivided surface; stripes that kink.

## Provenance

felixbfx/mulecreate brief_package/_claude/skills/subd-topology/SKILL.md

## Links

- part of [MuleCreate](../repo/felixbfx--mulecreate.md) (`repo:felixbfx/mulecreate`): method:build-hard-surface-parts-as-coded-subd-cages-with-topology-and-zebra-proof provenance names 'felixbfx mulecreate'
