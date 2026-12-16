# Prompt top-down orthographic room images for code reconstruction

Method · `method:prompt-top-down-orthographic-room-images-for-reconstruction`

A parameterised prompt template (room type, users, furniture, decorations, zones, style, palette, floor, shape) asks for a 90-degree overhead view with explicit walls, door gaps and windows and no text, so the image can be rebuilt as code.

- Source: https://github.com/YxuanAr/Code-as-Room/blob/33e3bfed081dfafa91b9432d1fb7eec7b23b50b3/image_prompt_gen/generated_prompts_example.json
- First published 2026-05-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/YxuanAr/Code-as-Room)
- Also called: Code-as-Room, floor plan image prompt, top-down room prompt
- 'code as room' also names, in rank order: `repo:yxuanar/code-as-room`

## When to use

Generating input images for an image-to-Blender room reconstruction pipeline or its tests.

## Decide

Constrain the view and structure so geometry is recoverable; vary content through slots.

## Inputs

Slot values per room.

## Method

Fill the template slots; require camera straight down, whole room centred on white, crisp wall thickness and corners, visible door openings and windows, mostly orthogonal walls, dense but zoned furniture, photoreal textures, and forbid perspective, isometric views, labels, arrows and watermarks. Feed the image to the staged agent, which records scene type, scale estimate and zones in a memory log before writing code.

## Expected artifact

Overhead room images plus a staged reconstruction run folder.

## Check

Walls, doors and windows are readable in the image; reconstructed room matches zone layout.

## Failure clue

Perspective creep or fused wall masses make wall extraction fail.

## Provenance

YxuanAr/Code-as-Room image_prompt_gen/generated_prompts_example.json @33e3bfe

## Links

- part of [Code-as-Room](../repo/yxuanar--code-as-room.md) (`repo:yxuanar/code-as-room`): method:prompt-top-down-orthographic-room-images-for-reconstruction provenance names 'yxuanar code as room'
- uses [blender](../tool/blender.md) (`tool:blender`): method:prompt-top-down-orthographic-room-images-for-reconstruction trigger names 'blender'
