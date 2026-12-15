# Author an SDF splat scene from a prompt and judge its screenshot

Method · `method:author-an-sdf-splat-scene-from-a-prompt-and-judge-its-screenshot`

Write a scene as SDF primitives grouped into rigid parts from a template, let workers sample Gaussian splats on the surfaces with baked lighting, shoot it headless with a script that fails on console errors or an unfinished bake, then open the PNG and judge it against the authoring checklist.

- Source: https://github.com/iamvillain/SyntaxSplat/blob/c940f5f5e1c9eb688c2bb271701eeb68fdf31934/CLAUDE.md
- First published 2026-11-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/iamvillain/SyntaxSplat)
- Also called: prompt to 3d scene, screenshot judge, sdf to splats, syntaxsplat
- 'syntaxsplat' also names, in rank order: `repo:iamvillain/syntaxsplat`

## When to use

A model must turn a text prompt into a small browser 3D scene.

## Decide

A scene is not done until its screenshot has been looked at against the checklist.

## Inputs

Prompt, scene template, finished example scene.

## Method

Copy the template to a new scene file and write primitives and parts. Serve the folder, run the shoot script with the scene id (options for orbit, elevation, still, budget). It prints the HUD line and console errors and exits non-zero on errors or an unfinished bake. Read the PNG and check it against the authoring checklist; fix and reshoot.

## Expected artifact

A scene file and its screenshot.

## Check

Shoot script exits 0 and the screenshot passes the checklist.

## Failure clue

Exit code non-zero from a bake that never finishes.

## Provenance

https://github.com/iamvillain/SyntaxSplat/blob/c940f5f5e1c9eb688c2bb271701eeb68fdf31934/CLAUDE.md

## Links

- part of [SyntaxSplat](../repo/iamvillain--syntaxsplat.md) (`repo:iamvillain/syntaxsplat`): method:author-an-sdf-splat-scene-from-a-prompt-and-judge-its-screenshot provenance names 'iamvillain syntaxsplat'
- uses [PNG](../format/png.md) (`format:png`): method:author-an-sdf-splat-scene-from-a-prompt-and-judge-its-screenshot summary names 'png'
