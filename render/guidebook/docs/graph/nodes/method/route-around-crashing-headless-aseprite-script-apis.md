# Route around crashing headless Aseprite script APIs

Method · `method:route-around-crashing-headless-aseprite-script-apis`

In Aseprite batch mode some scripting calls crash or silently do nothing; compute shading, gradients and region transforms in your own code and write pixels back.

- Source: https://github.com/MalloyTheDev/aseprite-mcp/blob/6657b734c1798f0af98daf0da5c216b92db0464e/docs/HEADLESS.md
- First published 2026-06-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/MalloyTheDev/aseprite-mcp)
- Also called: aseprite -b script, aseprite batch mode

## When to use

An agent tool or pipeline drives Aseprite headless (aseprite -b --script).

## Decide

Use whole-sprite commands that work; replace crashing or missing APIs with pixel-level code.

## Inputs

Sprite file; the intended edit.

## Method

1. Check the operation in a verdict table (works / crashes / no API). 2. Shading ink and gradient tool crash: step palette indices or compute the gradient per pixel. 3. Region rotate/scale/skew has no API: read into an Image, transform, write back. 4. Avoid calls that persist editor preferences.

## Expected artifact

Edited sprite written without crashing the batch process.

## Check

Re-open the sprite and diff pixels against the intended edit.

## Failure clue

Call returns success but sprite unchanged; batch process crashes; user editor preferences changed.

## Provenance

MalloyTheDev/aseprite-mcp docs/HEADLESS.md

## Links

- part of [aseprite-mcp](../repo/malloythedev--aseprite-mcp.md) (`repo:malloythedev/aseprite-mcp`): method:route-around-crashing-headless-aseprite-script-apis provenance names 'malloythedev aseprite mcp'
- uses [Aseprite file](../format/aseprite.md) (`format:aseprite`): method:route-around-crashing-headless-aseprite-script-apis summary names 'aseprite'
- uses [Aseprite](../tool/aseprite.md) (`tool:aseprite`): method:route-around-crashing-headless-aseprite-script-apis summary names 'aseprite'
