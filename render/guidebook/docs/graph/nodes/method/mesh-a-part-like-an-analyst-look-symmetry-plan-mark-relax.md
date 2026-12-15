# Hex-mesh a part like an analyst: look, use symmetry, plan blocks, mark and fix

Method · `method:mesh-a-part-like-an-analyst-look-symmetry-plan-mark-relax`

Agentic hex meshing: inspect geometry and pictures, defeature findings, mesh one symmetric cell and mirror it, read the block plan before applying, judge by worst elements, mark, relax, show sections.

- Source: https://github.com/tangency-labs/fieldcraft/blob/1d681a15f6e7744cc322491b7e80ca91e523df63/skills/fieldcraft-meshing/SKILL.md
- First published 2026-10-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/tangency-labs/fieldcraft)
- Also called: block structured mesh, fea preprocessing, hex meshing, scaled jacobian

## When to use

Before meshing any part that matters, or when a mesh has fans, slivers or a low scaled Jacobian.

## Decide

Primary features (walls, bosses, load path, thin direction) set the block topology; secondary features fit in or are removed; never mesh a symmetric part whole.

## Inputs

Part geometry, intended element size, loads.

## Method

Inspect bodies and features; run a geometry check at the planned size; take headless snapshots aimed at key features; test symmetry; plan; edit the plan; apply; measure quality and mark bad elements; relax; section pictures; report.

## Expected artifact

A conforming hex mesh with quality report and section images.

## Check

Worst-element scaled Jacobian above threshold; mirrored halves alike; every geometry finding explained.

## Failure clue

Unequal mirror halves or empty symmetry list on a symmetric part; fans around holes.

## Provenance

https://github.com/tangency-labs/fieldcraft/blob/1d681a15f6e7744cc322491b7e80ca91e523df63/skills/fieldcraft-meshing/SKILL.md

## Links

- part of [fieldcraft](../repo/tangency-labs--fieldcraft.md) (`repo:tangency-labs/fieldcraft`): method:mesh-a-part-like-an-analyst-look-symmetry-plan-mark-relax expected_artifact names 'hex mesh'
- uses [Abaqus input deck](../format/abaqus-inp.md) (`format:abaqus-inp`): read in tangency-labs/fieldcraft at 1d681a15f6e7: docs/meshing/literature.md names 'abaqus'
