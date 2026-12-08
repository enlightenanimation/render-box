# Write a clay-bound V2V prompt per video model

Method · `method:clay-previs-to-photoreal-video-prompt`

Turn a grey-clay previs into photoreal video: the prompt makes the clay clip the sole authority for layout, motion, camera and timing, and text supplies only appearance; phrasing, reference token and segmenting are adapted per model.

- Source: https://github.com/previsworld/previsworld (data/v2v/prompts/*)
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

- alternative to [Choose between clone, previs-plus-V2V and pure 3D render](choose-3d-film-route-clone-vs-previs-v2v-vs-pure-render.md) (`method:choose-3d-film-route-clone-vs-previs-v2v-vs-pure-render`): that method picks the previs-plus-V2V route; this one writes the V2V prompt once the route is chosen
- alternative to [render-studio-anchors](../skill/render-studio-anchors.md) (`skill:render-studio-anchors`): anchors restyle key frames; this conditions the whole clip on the clay video
- cites [PrevisWorld paper](../paper/arxiv--2612.02018.md) (`paper:arxiv:2612.02018`)
- part of [Choose between clone, previs-plus-V2V and pure 3D render](choose-3d-film-route-clone-vs-previs-v2v-vs-pure-render.md) (`method:choose-3d-film-route-clone-vs-previs-v2v-vs-pure-render`)
- part of [PrevisWorld](../repo/previsworld--previsworld.md) (`repo:previsworld/previsworld`)
- uses [MP4](../format/mp4.md) (`format:mp4`)
- uses [Kling 3.0](../model/kling-3-0.md) (`model:kling-3-0`)
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`)
- uses [Seedance (ByteDance video model)](../model/seedance.md) (`model:seedance`)
- uses [previs.render](../op/previs.render.md) (`op:previs.render`)
- uses [blender](../tool/blender.md) (`tool:blender`)

## Linked from

- [Build an unambiguous Blender blockout as the guide clip for a video-to-video pass](build-an-unambiguous-blockout-as-the-guide-clip-for-a-video-pass.md) (`method:build-an-unambiguous-blockout-as-the-guide-clip-for-a-video-pass`) uses this
- [Make a grey blockout photoreal by a target image and UV back-projection](make-a-grey-blockout-photoreal-by-target-image-and-uv-backprojection.md) (`method:make-a-grey-blockout-photoreal-by-target-image-and-uv-backprojection`) alternative to this
- [Order a greybox V2V prompt in fixed sections with falsifiable lines](order-greybox-v2v-prompt-sections-with-falsifiable-lines.md) (`method:order-greybox-v2v-prompt-sections-with-falsifiable-lines`) alternative to this
- [Order a greybox V2V prompt in fixed sections with falsifiable lines](order-greybox-v2v-prompt-sections-with-falsifiable-lines.md) (`method:order-greybox-v2v-prompt-sections-with-falsifiable-lines`) verifies this
- [Split a long V2V edit at seams with per-part interval clocks](split-a-long-v2v-realisation-at-a-seam-and-submit-each-part-whole.md) (`method:split-a-long-v2v-realisation-at-a-seam-and-submit-each-part-whole`) part of this
- [Compress a V2V prompt into timed camera beats](write-a-timed-action-script-v2v-prompt-when-the-reference-only-guides.md) (`method:write-a-timed-action-script-v2v-prompt-when-the-reference-only-guides`) alternative to this
