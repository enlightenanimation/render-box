# Build a room interior in headless Blender in five staged prompts

Method · `method:build-a-room-interior-in-headless-blender-in-five-staged-prompts`

One reusable prompt drives an agent to build a lit, textured interior with background Blender Python: plan metric layout and coordinates first, model with bevels and lathed props in named collections, create materials by node type names.

- Source: https://github.com/0xmulight/blender-kitchen/blob/45436143931d8fb87df9b4d3b45d411053ebafe2/PROMPT.md
- First published 2026-11-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/0xMulight/blender-kitchen)
- Also called: blender interior, headless blender prompt, kitchen scene

## When to use

An agent must build an interior scene from scratch in Blender without the UI.

## Decide

Real metres with Z up and a fixed origin; plan every bounding box before modelling so nothing floats or intersects; restyle by editing the prompt's style lines.

## Inputs

Local Blender 5 executable, style description.

## Method

Stage 1 find Blender and plan the metric layout in collections; stage 2 model (bevel modifiers, screw/lathe for round props, smooth shading) and build materials by clearing nodes and creating them by type id, never by localized display name; stages 3-5 light, cameras, render and save the .blend.

## Expected artifact

A .blend file and ray-traced renders from preset cameras.

## Check

Renders from each camera show no floating or intersecting objects; script runs headless without node lookup errors.

## Failure clue

Looking up nodes by display name (breaks under other UI languages); deprecated use_nodes calls.

## Provenance

0xmulight/blender-kitchen PROMPT.md

## Links

- part of [blender-kitchen](../repo/0xmulight--blender-kitchen.md) (`repo:0xmulight/blender-kitchen`): method:build-a-room-interior-in-headless-blender-in-five-staged-prompts provenance names '0xmulight blender kitchen'
- requires [blender](../tool/blender.md) (`tool:blender`): method:build-a-room-interior-in-headless-blender-in-five-staged-prompts inputs names 'blender'
