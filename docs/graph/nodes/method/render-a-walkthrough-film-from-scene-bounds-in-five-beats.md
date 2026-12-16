# Render a walkthrough film from scene bounds in five beats

Method · `method:render-a-walkthrough-film-from-scene-bounds-in-five-beats`

After a model builds a scene, make the review film yourself: derive a camera path from the visible bounds and a hero point in five eased beats, pull the camera back when geometry blocks the view, and render frames off-screen.

- Source: https://github.com/boxwrench/qwen4-35b-a3b-wrench/blob/62dcedf0194cb81279831c5d74bb7e1b974c61f4/ember/prompt-unity-walkthrough.md
- First published 2026-12-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/boxwrench/qwen4-35b-a3b-wrench)
- Also called: automatic camera tour, scene flythrough script, turntable walkthrough

## When to use

A generated scene in Unity, Blender or Godot needs a comparable video without relying on the model's own camera work.

## Decide

The harness, not the model, films every run with the same path recipe.

## Inputs

an open scene, output size, fps and duration

## Method

Compute bounds of visible renderers (ignore far outliers) and a hero point (the main camera's target or the bounds centre). Path in five equal beats: wide slow orbit, push-in to the hero, low eye-height sweep along the longest axis, close dolly near the highest object, rise and pull-back to the opening frame. Ease with smootherstep and blend look-at targets. Raycast from target to camera and pull back if blocked. Render with a temporary camera to a texture honouring post-processing; print progress and a done line.

## Expected artifact

a frame sequence or MP4 walkthrough per run

## Check

no frame inside geometry; close-up beats frame the intended object; duration matches the request

## Failure clue

camera facing walls or ceilings in interiors; close-ups too far to show detail

## Provenance

boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-unity-walkthrough.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-blender-tour.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-godot-tour.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-blender-tour-fix.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-godot-tour-fix.md

## Links

- part of [qwen4-35b-a3b-wrench](../repo/boxwrench--qwen4-35b-a3b-wrench.md) (`repo:boxwrench/qwen4-35b-a3b-wrench`): method:render-a-walkthrough-film-from-scene-bounds-in-five-beats provenance names 'boxwrench qwen4 35b a3b wrench'
- uses [blender](../tool/blender.md) (`tool:blender`): method:render-a-walkthrough-film-from-scene-bounds-in-five-beats trigger names 'blender'
- uses [godot](../tool/godot.md) (`tool:godot`): method:render-a-walkthrough-film-from-scene-bounds-in-five-beats trigger names 'godot'
- uses [Unity](../tool/unity.md) (`tool:unity`): method:render-a-walkthrough-film-from-scene-bounds-in-five-beats trigger names 'unity'
