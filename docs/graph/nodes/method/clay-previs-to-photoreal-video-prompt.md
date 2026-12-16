# Write a clay-bound V2V prompt per video model

Method · `method:clay-previs-to-photoreal-video-prompt`

Turn a grey-clay previs into photoreal video: the prompt makes the clay clip the sole authority for layout, motion, camera and timing, and text supplies only appearance; phrasing, reference token and segmenting are adapted per model.

- Source: https://github.com/previsworld/previsworld/tree/af2eab3a96323b21496e72285002ad608291afa0
- First published 2026-12-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/PrevisWorld/PrevisWorld)
- Also called: V2V prompt, V2V prompt template, clay to live action, clay to photoreal prompt, clay to real, greybox to photoreal, previs restyle prompt, previs to video, previs v2v prompt, reference video authority, reference video authority prompt, video edit prompt, white model realisation, white model to live action, white model video prompt, white model video-to-video

## When to use

A Blender clay or blockout video exists and a video-to-video model must render the final look without changing blocking or timing.

## Decide

Clay owns space, counts, paths, camera, cuts and event times; text owns identity, materials, light and natural performance. Say how literally to read the clay by detail level (blocks = placement only; detailed clay = structure but not approved styling).

## Inputs

Clay video; target duration; per-model max clip length and reference syntax (@video_1, <Video 1>, 'Video 1'); appearance description; optional reference images.

## Method

1. Open with an authority clause: the reference governs layout, entities, root paths, occlusion, camera, cuts and timing at original speed; forbid added cuts, replays, padding, freezing or speeding the tail. 2. State the clip's source interval and local clock. 3. Describe appearance consistently for whatever is visible, no clay-to-real transition, list what must not appear. 4. Give reference roles per detail level. 5. For models with shorter limits split into parts at stated seams, each with its own interval header. 6. Use the model's own reference token and language.

## Expected artifact

One prompt file per model per case, plus per-part prompts for segmented models.

## Check

Score the result with the agentic V2V judge (layout, camera, shots, trajectory, events) and compare cut times and start/end states with the clay clip.

## Failure clue

Model invents a cut or replays the story; clay look bleeds into the first frames; an off-screen entity is forced into view; segments drift at seams.

## Provenance

PrevisWorld data/v2v/prompts (kling4_0, minimax_h3, wan3_0, wan2_7_videoedit, sd2_5, lightx2v) at pin af2eab3

## Links

- part of [PrevisWorld](../repo/previsworld--previsworld.md) (`repo:previsworld/previsworld`): method:clay-previs-to-photoreal-video-prompt provenance names 'previsworld'
- uses [MP4](../format/mp4.md) (`format:mp4`): read in lovisdotio/video-to-texture at b3e7d1112a53: pipeline/02_ai_video/prompts.md names 'mp4'
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): method:clay-previs-to-photoreal-video-prompt provenance names 'minimax h3'
- uses [Seedance (ByteDance video model)](../model/seedance.md) (`model:seedance`): read in lovisdotio/video-to-texture at b3e7d1112a53: pipeline/02_ai_video/prompts.md names 'seedance 2 5'
- uses [blender](../tool/blender.md) (`tool:blender`): method:clay-previs-to-photoreal-video-prompt trigger names 'blender'

## Linked from

- [Make a grey blockout photoreal by a target image and UV back-projection](make-a-grey-blockout-photoreal-by-target-image-and-uv-backprojection.md) (`method:make-a-grey-blockout-photoreal-by-target-image-and-uv-backprojection`) alternative to this
- [Order a greybox V2V prompt in fixed sections with falsifiable lines](order-greybox-v2v-prompt-sections-with-falsifiable-lines.md) (`method:order-greybox-v2v-prompt-sections-with-falsifiable-lines`) alternative to this
- [Compress a V2V prompt into timed camera beats](write-a-timed-action-script-v2v-prompt-when-the-reference-only-guides.md) (`method:write-a-timed-action-script-v2v-prompt-when-the-reference-only-guides`) alternative to this
