# Port a shader to Kage in atlas pixel coordinates

Method · `method:port-a-shader-to-kage-in-atlas-pixel-coordinates`

Translate GLSL, Shadertoy, HLSL or Godot shaders into Ebitengine's Kage by working in pixel units relative to each image's atlas origin, sampling in source 0's space and returning premultiplied alpha.

- Source: https://github.com/hajimehoshi/ebiten/blob/35c627a775c9e92c6ed78a579e494e83fb03a9e0/skills/writing-kage-shaders/SKILL.md
- First published 2013-06-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/hajimehoshi/ebiten)
- Also called: ebitengine shader port, kage shader, shadertoy to kage
- 'kage shader' also names, in rank order: `repo:hajimehoshi/ebiten`

## When to use

A shader written for 0..1 UVs, bottom-left origin or straight alpha must run in Ebitengine.

## Decide

Always declare the pixel unit; make every coordinate origin-relative before scaling or wrapping, then add the origin back.

## Inputs

The source shader, the images it samples and their sizes.

## Method

Declare the pixel unit once. Replace gl_FragCoord and UV math with destination and source-0 positions minus their image origins. Express every sampling coordinate in source image 0's space. Replace uniforms and ternaries with Kage's Go-like forms; avoid integer division in float context. Return premultiplied colour. For rectangle draws make every source exactly the draw size. Compile-check the shader with a go test that calls the shader constructor.

## Expected artifact

A Kage shader that compiles and renders the same image as the original at any atlas placement.

## Check

Compile check passes; rendering the same effect onto images at different atlas positions gives identical output; r,g,b never exceed a.

## Failure clue

Effect shifts or tiles wrongly when the image moves in the atlas, or bright fringes from straight alpha.

## Provenance

hajimehoshi/ebiten skills/writing-kage-shaders/SKILL.md

## Links

- part of [Ebitengine](../repo/hajimehoshi--ebiten.md) (`repo:hajimehoshi/ebiten`): method:port-a-shader-to-kage-in-atlas-pixel-coordinates summary names 'ebitengine'
- uses [GLSL](../format/glsl.md) (`format:glsl`): method:port-a-shader-to-kage-in-atlas-pixel-coordinates summary names 'glsl'
- uses [Ebitengine](../tool/ebitengine.md) (`tool:ebitengine`): method:port-a-shader-to-kage-in-atlas-pixel-coordinates summary names 'ebitengine'
