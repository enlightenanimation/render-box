# Rebuild a 3D sketch from a sketch brief with gated rounds

Method · `method:rebuild-a-3d-sketch-from-a-sketch-brief-with-gated-rounds`

An artist's 3D sketch exports a brief (pictures, notes, USD scene, rules); the agent opens with a hook-printed gate status, asks real questions with marked pictures, tables what is certain, proposes units with dependencies.

- Source: https://github.com/felixbfx/mulecreate/blob/08f350a9997759779aa5483f9fb7f1d400b70c4b/AI_HANDBOOK.md
- First published 2026-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/felixbfx/MuleCreate)
- Also called: artist to agent handoff, mule, sketch brief
- 'sketch brief' also names, in rank order: `repo:felixbfx/mulecreate`

## When to use

An artist hands over a rough 3D sketch to be rebuilt properly by an agent.

## Decide

Nothing is built before the goal is confirmed; the level of the run sets depth.

## Inputs

Sketch Brief folder (conductor.md, project.md, brief.md, scene.usd, views).

## Method

Start in the brief folder so hooks run; quote the gate status; first round: questions with marked pictures, certain facts table, units and tracks; wait for answers; propose a short goal; build per unit; check against brief views.

## Expected artifact

Rebuilt model in Blender or Houdini matching the sketch.

## Check

Builder renders compared with the brief's hero views.

## Failure clue

Starting without the gate status; guessing forms instead of asking with a picture.

## Provenance

felixbfx/mulecreate sketch_machine/brief_package/STARTPROMPT.md, CLAUDE.md, docs/*.md

## Links

- part of [MuleCreate](../repo/felixbfx--mulecreate.md) (`repo:felixbfx/mulecreate`): method:rebuild-a-3d-sketch-from-a-sketch-brief-with-gated-rounds inputs names 'sketch brief'
- uses [USD](../format/usd.md) (`format:usd`): method:rebuild-a-3d-sketch-from-a-sketch-brief-with-gated-rounds summary names 'usd'
- uses [blender](../tool/blender.md) (`tool:blender`): method:rebuild-a-3d-sketch-from-a-sketch-brief-with-gated-rounds expected_artifact names 'blender'
