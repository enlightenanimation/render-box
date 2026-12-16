# Drive every spell effect through one shared fluid grid

Method · `method:drive-every-spell-effect-through-one-shared-fluid-grid`

Instead of separate particle effects, inject every effect as sources of density, heat and velocity into one grid fluid simulation, then quantise the result to the pixel palette, so effects collide and mix.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: grid fluid magic, pixel fluid spells, shared fluid vfx

## When to use

Several effects (fire, smoke, blood, magic) must interact on screen in a 2D or pixel style.

## Decide

Use one simulation domain for all effects rather than one emitter per effect.

## Inputs

Effect definitions as fluid sources (density, temperature, velocity, colour), grid size, palette.

## Method

Run a stable-fluids grid at low resolution; each effect adds sources and forces; advect colour or dye channels; map density and dye to the palette with ordered dithering; composite under sprites.

## Expected artifact

Frames or a clip where effects push, mix and extinguish each other in palette colours.

## Check

Two opposing effects visibly deflect each other; every output pixel uses a palette colour; frame time stays within budget.

## Failure clue

Effects pass through each other, colours outside the palette, grid blur washing out pixel edges.

## Provenance

saved reference (MAGOS: every spell is part of the same fluid simulation)
