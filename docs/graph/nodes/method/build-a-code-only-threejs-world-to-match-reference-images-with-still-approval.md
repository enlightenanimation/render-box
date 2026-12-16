# Build a code-only three.js world to match reference images with a still-approval gate

Method · `method:build-a-code-only-threejs-world-to-match-reference-images-with-still-approval`

Ask an agent to rebuild reference images as a three.js world with zero external assets, iterate until matched shots match the references, show stills for approval, and only then render the cinematic video offline at 4K.

- Source: https://github.com/leonxlnx/athenaion/blob/9b8bd23b39c458a50fb1201037360047781c45b5/docs/ART_BIBLE.md
- First published 2026-10-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/Leonxlnx/athenaion)
- Also called: athenaion prompt, no external assets, procedural three.js world, reference matching world build

## When to use

A detailed 3D environment must be generated entirely in code from a handful of reference images.

## Decide

Get quality from offline rendering, not real-time, when the GPU is weak; no video before the stills are approved.

## Inputs

Reference images, art bible and composition notes, hardware limits.

## Method

1) Rules: every mesh, texture and shader generated in code; match composition, scale, materials and colour; detail everywhere; work only in the project folder. 2) Iterate with many subagents; render the matching viewpoints as stills and compare to references. 3) Present stills; revise until approved. 4) Then render a slow-camera showcase (about 1 minute, 4K, 30 fps), no text.

## Expected artifact

Code-only three.js scene, approved still set, 4K showcase video.

## Check

Side-by-side stills against each reference; no asset file loaded at runtime.

## Failure clue

Oversaturated or grey output; repeated copy-paste props; video rendered before approval.

## Provenance

https://github.com/Leonxlnx/athenaion/tree/9b8bd23b39c458a50fb1201037360047781c45b5/docs/PROMPT.md

## Links

- part of [athenaion](../repo/leonxlnx--athenaion.md) (`repo:leonxlnx/athenaion`): method:build-a-code-only-threejs-world-to-match-reference-images-with-still-approval provenance names 'leonxlnx athenaion'
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): read in leonxlnx/athenaion at 9b8bd23b39c4: docs/ART_BIBLE.md names 'three', which op:web.capture runs (tool:three)
- uses [three](../tool/three.md) (`tool:three`): method:build-a-code-only-threejs-world-to-match-reference-images-with-still-approval summary names 'three'
