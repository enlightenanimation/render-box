# Block shots in a headless Blender greybox before paying for generation

Method · `method:block-shots-in-headless-blender-greybox-before-paying-for-generation`

Treat the greybox as the dev environment and the video model as production: probe joints, compute framing numbers, scan occluders, draw a plan view, get human sign-off on a review render, then render the model pass, check the prompt and verify cuts.

- Source: https://github.com/7ohnson/VLM-Generation-Harness/blob/2c64ed4ddcbc6f002e3afd15c7c7492ddd0ae0ca/SKILL.md
- First published 2026-08-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/7ohnson/VLM-Generation-Harness)
- Also called: blockout pipeline, greybox harness, previs dev environment

## When to use

Several clips must share one room, cut on exact seconds or obey locks such as a prop that moves once.

## Decide

Spend nothing on generation until the free greybox steps pass and a person confirms the review render.

## Inputs

Scene script from a template with a SHOTS table (id, camera, start, end).

## Method

1) Copy the scene template. 2) Run probe, project and blockers to get joint positions, framing and occlusion numbers. 3) Draw a top plan with frusta. 4) Render a review animation and get sign-off. 5) Render the flat model pass to video with ffmpeg. 6) Write the prompt and run the prompt checker. 7) Generate, then verify cuts and build a contact sheet from the result against the scene file.

## Expected artifact

Signed-off review video, model-pass video, checked prompt, generated clip with a cut-verification report.

## Check

Cut verification and contact sheet read times from the scene file, never from the prompt.

## Failure clue

An all-grey frame means geometry swallowed the subject; a cut that verifies against the prompt only is circular.

## Provenance

7ohnson/VLM-Generation-Harness SKILL.md, docs/01-pipeline.md at 2c64ed4d

## Links

- alternative to [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`): both block in headless Blender; this one adds an occluder scan, plan view and prompt check aimed at V2V
- part of [VLM-Generation-Harness](../repo/7ohnson--vlm-generation-harness.md) (`repo:7ohnson/vlm-generation-harness`): method:block-shots-in-headless-blender-greybox-before-paying-for-generation provenance names '7ohnson vlm generation harness'
- uses [blender](../tool/blender.md) (`tool:blender`): read in 7ohnson/vlm-generation-harness at 2c64ed4ddcbc: README.en.md names 'blender'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:block-shots-in-headless-blender-greybox-before-paying-for-generation method names 'ffmpeg'

## Linked from

- [Verify generated cuts against the greybox scene](../verifier/verify-generated-cuts-against-the-greybox-scene.md) (`verifier:verify-generated-cuts-against-the-greybox-scene`) verifies this
