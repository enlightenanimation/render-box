# Write look prompts from structure renders of hero cameras

Method · `method:write-look-prompts-from-structure-renders-of-hero-cameras`

For look pictures of a sketched 3D scene, write one look paragraph from the artist's notes (place, purpose, materials, wear, light) and per-camera shot notes naming forms front to back.

- Source: https://github.com/felixbfx/mulecreate/blob/08f350a9997759779aa5483f9fb7f1d400b70c4b/AI_HANDBOOK.md
- First published 2026-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/felixbfx/MuleCreate)
- Also called: look development prompt, structure image prompt

## When to use

An artist wants styled images from fixed camera views of a blocked 3D scene.

## Decide

Shapes and positions come from the structure image, never from the text; ask with a picture where a form is unclear.

## Inputs

Hero camera renders, artist notes and reference pictures.

## Method

Write look.txt with the artist; write shots.md (pairs of wide and close views, what each settles); get approval; run the prompt builder to write prompts, inputs and steps; generate; approve per camera.

## Expected artifact

Prompt files, input images and approved look pictures per camera.

## Check

Artist approval per camera; prompts contain no positions or shapes.

## Failure clue

Describing geometry in the prompt and fighting the structure image.

## Provenance

felixbfx/mulecreate sketch_machine/brief_recipes/mule_image/CLAUDE.md and image/build_prompts.py

## Links

- part of [MuleCreate](../repo/felixbfx--mulecreate.md) (`repo:felixbfx/mulecreate`): method:write-look-prompts-from-structure-renders-of-hero-cameras provenance names 'felixbfx mulecreate'
