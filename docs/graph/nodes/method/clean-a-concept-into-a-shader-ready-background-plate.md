# Clean a concept into a shader-ready background plate

Method · `method:clean-a-concept-into-a-shader-ready-background-plate`

Before a water shader runs over generated art, edit the approved concept to remove painted surface effects (caustic nets, glints, ripples, test figures) and restore the seabed, then relight that clean plate for night so day and night stay pixel-registered.

- Also called: day night registered plates, production plate, remove painted effects

## When to use

Generated scene art will be animated by runtime effects that would double up with painted ones.

## Decide

Plates carry geometry and colour only; motion effects belong to the shader.

## Inputs

Approved concept image.

## Method

Edit 1: remove figure, shadows, ripples, caustic lace, glints and painted wave lines, restore seabed; Edit 2: relight the clean day plate using the approved night concept as lighting reference only, preserving every edge; then derive depth or masks for the shader.

## Expected artifact

Registered day and night plates with empty water.

## Check

Pixel diff of day vs night outside lit areas shows aligned edges; no painted effects remain.

## Failure clue

Shader caustics stacked on painted caustics; night plate geometry drifts from day.

## Provenance

github.com/winkidney/pixel-art-water-vfx-demo docs/assets/stone-basin/*-plate-prompt.txt

## Links

- part of [pixel-art-water-vfx-demo](../repo/winkidney--pixel-art-water-vfx-demo.md) (`repo:winkidney/pixel-art-water-vfx-demo`)
- uses [Layer pixel-art water effects in separate passes](layer-pixel-art-water-effects-in-separate-passes.md) (`method:layer-pixel-art-water-effects-in-separate-passes`)
- uses [godot](../tool/godot.md) (`tool:godot`)
