# Rig cloth with bone chains for follow-through

Method · `method:rig-cloth-with-bone-chains-for-follow-through`

Give skirts, scarves, ribbons and hat brims their own short bone chains with lagged rotation, so a code-built character's cloth trails motion without a cloth simulation.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: cloth bone chain, follow through rig, secondary motion bones

## When to use

An agent-built Blender character walks or turns and loose cloth looks glued to the body.

## Decide

Use bone chains with delayed, damped rotation for stylised cloth; reserve cloth simulation for realistic fabric.

## Inputs

Character mesh split into body and cloth parts, base armature, front/side/back concepts.

## Method

1. Build the hero part by part from the concepts. 2. Rig the body. 3. Add 3-6 bone chains through each cloth part, parented to the nearest body bone. 4. Weight cloth to its chain. 5. Drive each chain bone with a lagged copy of its parent's motion plus damping. 6. Animate the walk.

## Expected artifact

Walk cycle where cloth tips trail the body by a few frames and settle after stops.

## Check

Measure tip lag in frames on a turn: tips should peak after the body and settle within a set window; no cloth passes into the body.

## Failure clue

Cloth snaps or jitters at loop seams: the lag is not cyclic over the walk.

## Provenance

saved reference; saved reference

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): method:rig-cloth-with-bone-chains-for-follow-through trigger names 'blender'
