# Choose explainer art route by observed image generation

Method · `method:choose-explainer-art-route-by-observed-image-generation`

Before a pixel-art explainer, check whether an image generator is actually callable; with one, make 4x4 action sheets and separate expression sheets from a reference; without one, build flat-faced code-drawn characters; both get scene and narration.

- Source: https://github.com/hruiccc/ruic-pixel-explainer/blob/16b539a12a3e863d8f731463a21822a7e99b0613/SKILL.md
- First published 2026-10-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/HRuiCcc/RuiC-pixel-explainer)
- Also called: code-drawn characters, image-gen capability check, pixel explainer
- 'pixel explainer' also names, in rank order: `repo:hruiccc/ruic-pixel-explainer`, `project:8bitscience-style-pixel-explainer-skill`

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

- part of [RuiC-pixel-explainer](../repo/hruiccc--ruic-pixel-explainer.md) (`repo:hruiccc/ruic-pixel-explainer`): method:choose-explainer-art-route-by-observed-image-generation provenance names 'hruiccc ruic pixel explainer'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in hruiccc/ruic-pixel-explainer at 16b539a12a3e: SKILL.md names 'ffmpeg'
- verifies [MP4](../format/mp4.md) (`format:mp4`): method:choose-explainer-art-route-by-observed-image-generation method names 'mp4'
