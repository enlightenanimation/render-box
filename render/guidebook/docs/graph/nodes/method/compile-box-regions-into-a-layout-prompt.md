# Compile box regions into a layout prompt

Method · `method:compile-box-regions-into-a-layout-prompt`

For images with text or fixed placements, write absolute-pixel boxes per element and compile them into the model's layout convention at the generation size.

- Source: https://github.com/invoke-ai/invokeai/blob/254193564d7f51809c57b3a46e512a1a39f08d07/invokeai/app/invocations/moss_image/moss_image_layout_prompt.py
- First published 2022-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/invoke-ai/InvokeAI)
- Also called: FLUX.3 layout, MOSS-Image layout, bbox prompt, layout prompt

## When to use

The image must place text, logos or objects at given positions.

## Decide

Default to a prose caption; switch to a layout draft only when visible text, designed images or fixed placements matter.

## Inputs

Generation width and height; regions with xyxy pixel boxes and their content.

## Method

Author boxes in absolute pixels, then convert to the model's coordinate space and serialization at generation time.

## Expected artifact

A layout prompt the generator reads, with regions in its convention.

## Check

Detect or OCR the generated regions and compare their boxes with the requested ones.

## Failure clue

Boxes authored for one size and reused at another; mixing normalized and pixel coordinates.

## Provenance

invoke-ai/invokeai invocations flux3_layout_prompt.py, moss_image_layout_prompt.py

## Links

- part of [invokeai](../repo/invoke-ai--invokeai.md) (`repo:invoke-ai/invokeai`): method:compile-box-regions-into-a-layout-prompt provenance names 'invoke ai invokeai'
