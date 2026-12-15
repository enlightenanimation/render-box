# Rig a 2D character from one illustration via layer split

Method · `method:rig-a-2d-character-from-one-illustration-via-layer-split`

Split a single drawing into named, inpainted part layers with a layer-separation model, auto-rig the layers into a deformable model, then check the rest pose against the drawing by pixel diff and each motion parameter by eye.

- Source: https://github.com/hyperlogue/catchlight/blob/50715bc81a5dbc522b89a5015316e4d2d65b062c/skills/catchlight-model-from-illustration/SKILL.md
- First published 2026-09-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/hyperlogue/catchlight)
- Also called: illustration to puppet, layer decomposition rig, live2d style rig, vtuber model from drawing

## When to use

A user wants an animatable character from one illustration or a layered PSD.

## Decide

Skip the split when layered art exists; otherwise split with a model that inpaints occluded regions; name layers by the rigger's tags.

## Inputs

Drawing or PSD, layer-separation model, auto-rigger, renderer CLI.

## Method

Split into front-to-back RGBA parts (eye whites, irises, lashes separate when motion needs them). Package them in the rigger's layer format. Rig. Render the model at defaults and diff against the drawing; explain every difference. Render poses across each parameter and reject tears or holes. Map standard humanoid controls. Fix failures in the layers or rig options, not by retouching renders.

## Expected artifact

A rigged model file whose rest pose reproduces the drawing.

## Check

Rest-pose pixel diff with named reasons; per-parameter pose renders without holes.

## Failure clue

Holes behind moving parts, missing mouth shapes or closed eyes, unmapped controls with available params.

## Provenance

hyperlogue/catchlight skills/catchlight-model-from-illustration/SKILL.md

## Links

- alternative to [Rig a sprite on depth-ordered named layers](rig-a-sprite-on-depth-ordered-named-layers.md) (`method:rig-a-sprite-on-depth-ordered-named-layers`): starts from one flat drawing and inpaints hidden parts before rigging
- part of [Catchlight](../repo/hyperlogue--catchlight.md) (`repo:hyperlogue/catchlight`): method:rig-a-2d-character-from-one-illustration-via-layer-split provenance names 'hyperlogue catchlight'
- uses [Catchlight model (.clm)](../format/clm.md) (`format:clm`): method:rig-a-2d-character-from-one-illustration-via-layer-split provenance names 'catchlight model'
- uses [See-through](../model/see-through.md) (`model:see-through`): read in hyperlogue/catchlight at 6f9173dd2b4f: skills/catchlight-model-from-illustration/SKILL.md names 'see through'
