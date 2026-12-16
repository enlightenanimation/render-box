# Build a CAD mechanism from world points and check every pose

Method · `method:build-a-cad-mechanism-from-world-points-and-check-every-pose`

Lay out every pin, slide and hinge as world coordinates and expected values per pose before joining parts, give joint origins by those coordinates, and check each drive step against a number you computed.

- Source: https://github.com/tangency-labs/solidcraft/blob/3ccfe251c9463648fb1b5e9bd82434a1770e7d87/skills/solidcraft-mechanisms/SKILL.md
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/tangency-labs/solidcraft)
- Also called: assembly joints, degrees of freedom check, linkage motion study

## When to use

An assembly or linkage must be built, driven or animated through a CAD MCP server (joints, rigid groups, motion links, closed loops).

## Decide

Decide joint types and origins from a world-point table; never trust a drive that reports success without a measured change.

## Inputs

part models, the mechanism as pins/axes in world space, expected values per pose

## Method

List each pivot and axis with the two parts it joins and the expected joint value at each pose. Ground one component, create joints at the listed origins, group rigid parts, add motion links for coupled drives and close loops last. Drive one pose at a time and measure positions and angles against the table; check degrees of freedom when a drive moves nothing or a part jumps on joining.

## Expected artifact

an assembly with joints and a motion study whose poses match the computed table

## Check

per pose, measured part positions and joint values equal the hand-computed ones

## Failure clue

a drive that returns success but moved nothing; a part that jumps when joined (wrong origin); a drive that stops early in a closed loop

## Provenance

tangency-labs/solidcraft@3ccfe251c9 skills/solidcraft-mechanisms/SKILL.md

## Links

- part of [SolidCraft](../repo/tangency-labs--solidcraft.md) (`repo:tangency-labs/solidcraft`): method:build-a-cad-mechanism-from-world-points-and-check-every-pose provenance names 'tangency labs solidcraft'
