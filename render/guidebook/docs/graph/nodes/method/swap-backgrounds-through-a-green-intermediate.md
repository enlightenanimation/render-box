# Swap a background through a green intermediate

Method · `method:swap-backgrounds-through-a-green-intermediate`

Replace the background with flat green first, then generate the new background from that image, for better subject integration than a one-step swap.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: green intermediate, two-step background swap

## When to use

An image edit must place a subject on a new background and one-step swaps leave halos or mismatched light.

## Decide

Split into two edits: isolate on green, then compose the new scene.

## Inputs

Source image, new background description or plate.

## Method

Edit 1: replace background with flat chroma green; Edit 2: from the green image, generate the new background and matching light; optionally key the green with op:image.remove_background for a clean matte.

## Expected artifact

Green intermediate and final composite.

## Check

Edge band around the subject has no residue of the old background; subject colour unchanged (op:measure.visual on subject crop).

## Failure clue

Green spill on hair or edges in the final image.

## Provenance

saved reference

## Links

- uses [image.remove_background](../op/image.remove_background.md) (`op:image.remove_background`): method:swap-backgrounds-through-a-green-intermediate method names image.remove_background
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): method:swap-backgrounds-through-a-green-intermediate check names measure.visual
