# Build a visual-novel character set in staged ComfyUI workflows

Method · `method:build-a-visual-novel-character-set-in-staged-comfyui-workflows`

Make a consistent visual-novel character in ordered workflow stages: create or clone the base sheet, dress it, generate emotion variants, extra poses, then backgrounds and composed CG scenes.

- Source: https://github.com/ahekot/comfyui_vnccs/blob/3498e860bb987a74f15d2aa64bff19030d20502b/README.md
- First published 2025-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/AHEKOT/ComfyUI_VNCCS)
- Also called: VNCCS, character sheet, emotion set, visual novel sprites
- 'character sheet' also names, in rank order: `skill:render-box-character-showcase-and-turnaround`, `repo:ukr8b3g-cmyk/h3-character-sheet-designer`, `method:admit-production-assets-only-when-continuity-needs-them`
- 'visual novel sprites' also names, in rank order: `method:make-an-expression-sprite-set-from-one-character-image`
- 'vnccs' also names, in rank order: `repo:ahekot/comfyui_vnccs`

## When to use

A game needs one character in many outfits, emotions and poses.

## Decide

Each stage reads the previous stage output, so identity stays fixed.

## Inputs

Character description or reference image.

## Method

Run creator or cloner; then clothes; then emotions; then poses; then background creator and CG composer; review each stage before the next.

## Expected artifact

Sprite sets per outfit and emotion, backgrounds, CGs.

## Check

Same face and proportions across all outputs.

## Failure clue

Identity drift between stages; skipping review.

## Provenance

ahekot/comfyui_vnccs workflows/VNCCS_3.4_*.json

## Links

- part of [ComfyUI_VNCCS](../repo/ahekot--comfyui_vnccs.md) (`repo:ahekot/comfyui_vnccs`): method:build-a-visual-novel-character-set-in-staged-comfyui-workflows provenance names 'ahekot comfyui vnccs'
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): method:build-a-visual-novel-character-set-in-staged-comfyui-workflows provenance names 'comfyui'
