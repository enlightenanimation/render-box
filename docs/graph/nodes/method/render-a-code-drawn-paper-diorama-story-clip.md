# Render a code-drawn paper diorama story clip from a browser page

Method · `method:render-a-code-drawn-paper-diorama-story-clip`

Draw a vertical story clip entirely on a canvas in a cut-paper look (pop-up scenes, captions on torn strips, synthesized paper sounds) and render the page to an mp4 with audio via headless Chrome and ffmpeg.

- Also called: canvas video, kradas, paper diorama, pop-up book clip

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

- part of [kradas](../repo/keaykub--kradas.md) (`repo:keaykub/kradas`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
