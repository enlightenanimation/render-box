# Pick pose, costume and face references from a tagged catalog for image edits

Method · `method:pick-pose-costume-and-face-references-from-a-tagged-catalog`

Split a character request into pose, outfit and face/hair parts, look each up in a tagged catalog of reference images, offer two or three candidates, and feed the chosen references to a multi-image edit workflow.

- Also called: costume reference, portrait reference, pose reference, qwen image edit 3 images, reference library

## When to use

A generated image or video needs a precise pose, outfit or face that text alone controls poorly.

## Decide

Use catalog references for what words cannot pin down; respect each source's licence and content limits.

## Inputs

User description; catalogs (pose by category/view, outfits by season/item/colour, portraits by hair length/style).

## Method

1) Split the description into pose, costume and face keywords. 2) Search each catalog's CSV by category, name, view angle and tags. 3) Offer 2-3 candidates. 4) Load portrait, costume and pose images into a three-input image-edit workflow. 5) Generate.

## Expected artifact

Chosen reference images and the edited result.

## Check

Result keeps the face, wears the outfit and holds the pose.

## Failure clue

Mixing incompatible view angles between pose and portrait references.

## Provenance

anhao/ai-pose-gallery-zh skills/; src/workflows/qwen_image_edit_2509_3img.api.json

## Links

- part of [ai-pose-gallery-zh](../repo/anhao--ai-pose-gallery-zh.md) (`repo:anhao/ai-pose-gallery-zh`)
- requires [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)
