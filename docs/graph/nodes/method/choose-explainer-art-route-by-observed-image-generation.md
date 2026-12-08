# Choose explainer art route by observed image generation

Method · `method:choose-explainer-art-route-by-observed-image-generation`

Before a pixel-art explainer, check whether an image generator is actually callable; with one, make 4x4 action sheets and separate expression sheets from a reference; without one, build flat-faced code-drawn characters; both get scene and narration.

- Also called: code-drawn characters, image-gen capability check, pixel explainer

## When to use

Making a voiced 16:9 pixel RPG explainer.

## Decide

Readable images, a script in the folder or a model name are not proof of generation capability; do not install plugins or hunt keys for it.

## Inputs

Topic script, reference film for pixel scale and pacing.

## Method

Probe the host for a real generator; pick route A (generated sheets registered as PNG frames) or route B (code characters); build character-specific scenes and props; narrate; render 1920x1080 30 fps MP4 with an editable project.

## Expected artifact

MP4 plus editable project files.

## Check

Route matches the observed capability; video plays with narration.

## Failure clue

Plans assuming a generator that is not callable.

## Provenance

hruiccc/ruic-pixel-explainer SKILL.md

## Links

- part of [RuiC-pixel-explainer](../repo/hruiccc--ruic-pixel-explainer.md) (`repo:hruiccc/ruic-pixel-explainer`)
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
