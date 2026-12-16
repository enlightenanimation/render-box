# Clean-up and removal

Style · `style:footage-with-vfx/clean-up-and-removal`

Something removed, nothing added: clean plate by inpainting or patch tracking; success is zero flicker over 5 frames. Route: video.segment > image.inpaint (per plate) > track > composite. Reference: https://www.youtube.com/watch?v=ohd3TYzX4uI

- Source: docs/index/grid-sublooks.jsonl:171
- Also called: paint out, remove object, wire removal
- 'wire removal' also names, in rank order: `skill:render-box-vfx-shot-on-footage`

## Links

- part of [Footage with VFX](footage-with-vfx.md) (`style:footage-with-vfx`): docs/index/grid-sublooks.jsonl:171
- uses [image.inpaint](../op/image.inpaint.md) (`op:image.inpaint`): style:footage-with-vfx/clean-up-and-removal summary names image.inpaint
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): style:footage-with-vfx/clean-up-and-removal summary names video.segment
