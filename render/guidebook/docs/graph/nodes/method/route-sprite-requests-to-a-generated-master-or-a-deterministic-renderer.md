# Route sprite requests to a generated master or a deterministic renderer

Method · `method:route-sprite-requests-to-a-generated-master-or-a-deterministic-renderer`

Route a pixel-art request by asset kind: characters, creatures and effects get one image-model master then deterministic rig animation; props and terrain are drawn from a JSON spec of pixel, rect, line, ellipse and polygon commands; tilesets as one atlas.

- Source: https://github.com/johnkinyanjui/sprite-maker/blob/9de73a6136a1a045af2e8769349fbadc17dbef69/README.md
- First published 2026-08-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/JohnKinyanjui/sprite-maker)
- Also called: pixel art agent, sprite generation, sprite rig
- 'pixel art agent' also names, in rank order: `repo:eyamans/texel-studio`
- 'sprite generation' also names, in rank order: `method:run-a-local-2d-game-asset-pipeline-with-style-guide-and-qa-repair`, `method:choose-generated-asset-sources-by-type-and-budget`, `method:codex-gpt-image-2-5-flare`
- 'sprite rig' also names, in rank order: `method:rig-a-sprite-on-depth-ordered-named-layers`

## When to use

An agent must produce game-ready sprite PNGs from short prompts.

## Decide

Image model only for the master; all frames from deterministic renderers; never reproduce protected characters.

## Inputs

Prompt, canvas size, frame count, palette preset.

## Method

Infer missing details from style presets; pick the harness for the kind; for rigged assets suggest joints, fit the rig, render pose keyframes; for props write the spec and run the renderer; validate PNGs.

## Expected artifact

Transparent PNG frames or an atlas.

## Check

Palette size, silhouette readability and frame count checked on output.

## Failure clue

Using the image model per frame (identity drift).

## Provenance

johnkinyanjui/sprite-maker src-tauri/resources/skills/sprite-director/SKILL.md, docs/en

## Links

- alternative to [Animate a sprite character as one image-to-video clip per action from one master](animate-a-sprite-character-one-i2v-clip-per-action-from-one-master.md) (`method:animate-a-sprite-character-one-i2v-clip-per-action-from-one-master`): deterministic rig frames instead of video-model clips
- part of [sprite-maker](../repo/johnkinyanjui--sprite-maker.md) (`repo:johnkinyanjui/sprite-maker`): method:route-sprite-requests-to-a-generated-master-or-a-deterministic-renderer provenance names 'johnkinyanjui sprite maker'
- uses [PNG](../format/png.md) (`format:png`): method:route-sprite-requests-to-a-generated-master-or-a-deterministic-renderer expected_artifact names 'png'
