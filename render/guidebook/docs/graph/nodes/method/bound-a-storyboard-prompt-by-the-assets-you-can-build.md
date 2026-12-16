# Bound a storyboard prompt by the assets you can build

Method · `method:bound-a-storyboard-prompt-by-the-assets-you-can-build`

Ask an image-capable model for a previs storyboard while listing exactly what can be built (rig, mocap moves, building kit, props, camera kit) and what is impossible, and require a top-down map, timed panels and a shot table.

- Source: https://github.com/mromidev/claude-blender-skills/blob/567116bf3514ce0e469c2cb5cb04fa974fca217a/README.md
- First published 2026-10-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/mromidev/claude-blender-skills)
- Also called: previs prompt, shot table, storyboard prompt
- 'shot table' also names, in rank order: `method:storyboard-lint-then-render-per-shot-with-gated-delivery`
- 'storyboard prompt' also names, in rank order: `method:write-ai-shortfilm-prompts-in-five-stages`

## When to use

Planning a short Blender shot from reference clips you like.

## Decide

References are inspiration only; every motion must be physically caused; fix duration, fps and shot count up front.

## Inputs

3 to 8 reference screenshots, the asset list, duration and frame rate.

## Method

State goal and physics rule; list buildable assets and forbidden elements; set length and cuts; request in order: scene idea, top-down map with path, anchors and camera path, 8 to 12 timed pencil panels with motion arrows, and a shot table (lens, camera position, move, action, anchor, release moment).

## Expected artifact

A map, storyboard sheet and shot table the Blender build follows.

## Check

Every shot in the table uses only listed assets and sums to the fixed duration.

## Failure clue

Boards that need characters, interiors or effects the asset list cannot supply.

## Provenance

https://github.com/mromidev/claude-blender-skills (skills/blender-film/notes/storyboard-image-prompt.md)

## Links

- alternative to [render-studio-storyboard](../skill/render-studio-storyboard.md) (`skill:render-studio-storyboard`): a single-prompt board from an external image model instead of the studio's locked-look thumbnails
- part of [claude-blender-skills](../repo/mromidev--claude-blender-skills.md) (`repo:mromidev/claude-blender-skills`): method:bound-a-storyboard-prompt-by-the-assets-you-can-build provenance names 'mromidev claude blender skills'
