# Generate a 3x3 contact sheet of shot types from one image

Method · `method:generate-a-3x3-contact-sheet-of-shot-types-from-one-image`

Feed one approved still and a prompt asking for a 3x3 grid of different shot types of the same scene; pick panels as keyframes and only then spend on video.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: cinematic contact sheet, coverage grid prompt, nine shot grid

## When to use

An approved still must become coverage (wide, medium, close, angles) for a sequence before video generation.

## Decide

Generate coverage in one image call as a grid so identity and lighting stay shared; animate only chosen panels.

## Inputs

One approved still, a prompt naming nine shot types, an image model that accepts a reference.

## Method

Ask for a 3x3 grid with labelled shot types; split the grid into nine frames; upscale chosen frames; send each as a first frame to a video model.

## Expected artifact

Nine consistent stills and short clips from the chosen ones.

## Check

Split panels share face identity and palette with the source; each panel matches its requested shot size.

## Failure clue

Panels repeat the same framing, identity drifts across panels, grid lines bleed into crops.

## Provenance

saved reference (Nano Banana Pro grid then Sora 2)

## Links

- alternative to [render-studio-storyboard](../skill/render-studio-storyboard.md) (`skill:render-studio-storyboard`): generated coverage grid vs boards drawn from lit previs
- uses [Nano Banana Pro](../model/nano-banana-pro.md) (`model:nano-banana-pro`): method:generate-a-3x3-contact-sheet-of-shot-types-from-one-image provenance names 'nano banana pro'
- uses [Sora 2](../model/sora-2.md) (`model:sora-2`): method:generate-a-3x3-contact-sheet-of-shot-types-from-one-image provenance names 'sora 2'
