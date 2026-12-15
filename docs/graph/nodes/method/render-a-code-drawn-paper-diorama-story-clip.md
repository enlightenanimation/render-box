# Render a code-drawn paper diorama story clip from a browser page

Method · `method:render-a-code-drawn-paper-diorama-story-clip`

Draw a vertical story clip entirely on a canvas in a cut-paper look (pop-up scenes, captions on torn strips, synthesized paper sounds) and render the page to an mp4 with audio via headless Chrome and ffmpeg.

- Source: https://github.com/keaykub/kradas/blob/7fe86e10b254b46c6e7ca1df7ec3db65f5b686dc/SKILL.md
- First published 2026-11-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/keaykub/kradas)
- Also called: canvas video, kradas, paper diorama, pop-up book clip
- 'kradas' also names, in rank order: `repo:keaykub/kradas`
- 'paper diorama' also names, in rank order: `method:papercraft-pop-up-diorama-style`, `method:build-one-handcraft-miniature-scene-and-reuse-it-across-web-book-video-and-posters`

## When to use

A short storybook/paper-style clip is wanted with no image model and no build step.

## Decide

Everything is code: scenes, captions and sound synthesis in plain browser modules.

## Inputs

Story beats and captions.

## Method

1) Write the scene script for the page. 2) Preview in the browser. 3) Run the render script to capture frames and audio from headless Chrome. 4) Mux with ffmpeg.

## Expected artifact

A 9:16 mp4 with audio.

## Check

Clip plays with captions and sound in sync.

## Failure clue

Frame timing tied to wall clock instead of a frame counter.

## Provenance

keaykub/kradas SKILL.md

## Links

- part of [kradas](../repo/keaykub--kradas.md) (`repo:keaykub/kradas`): method:render-a-code-drawn-paper-diorama-story-clip provenance names 'keaykub kradas'
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:render-a-code-drawn-paper-diorama-story-clip method names 'ffmpeg'
