# Build a visual-novel character set in staged ComfyUI workflows

Method · `method:build-a-visual-novel-character-set-in-staged-comfyui-workflows`

Make a consistent visual-novel character in ordered workflow stages: create or clone the base sheet, dress it, generate emotion variants, extra poses, then backgrounds and composed CG scenes.

- Source: https://github.com/ahekot/comfyui_vnccs
- Also called: VNCCS, character sheet, emotion set, visual novel sprites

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

- part of [ComfyUI_VNCCS](../repo/ahekot--comfyui_vnccs.md) (`repo:ahekot/comfyui_vnccs`)
- requires [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)
