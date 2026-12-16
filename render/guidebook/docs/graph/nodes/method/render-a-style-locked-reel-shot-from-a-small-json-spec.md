# Render a style-locked reel shot from a small JSON spec

Method · `method:render-a-style-locked-reel-shot-from-a-small-json-spec`

Package each motion-graphics style as a skill with a fixed render kit: the agent gathers words or real numbers, writes a small spec JSON, renders headless WebGL or GSAP to 9:16 video, and checks a snapshot.

- Source: https://github.com/artemnovitckii/claude-animation-skills/blob/53f914f7c694b4d4db707e34ebf9af5b3fc18814/README.md
- First published 2026-11-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/artemnovitckii/claude-animation-skills)
- Also called: motion graphics template, reel animation skill, spec to video

## When to use

A user wants a short vertical motion-graphics shot in a known style, with no footage.

## Decide

Pick the style skill; the agent edits data, not animation code; never invent chart data.

## Inputs

Captions or labels, real data points, style choice.

## Method

Set up the kit once; write <name>.<style>.json; run build.py (about 10 s); look at a snapshot frame; iterate on words and timing; deliver the MP4.

## Expected artifact

A 9:16 MP4 in the chosen style.

## Check

Snapshot frame shows labels readable and in frame; data points match the user's numbers.

## Failure clue

Agent rewrites the scene code and breaks the style, or fabricates intermediate data points.

## Provenance

https://github.com/artemnovitckii/claude-animation-skills skills/*/SKILL.md

## Links

- part of [Claude animation skills](../repo/artemnovitckii--claude-animation-skills.md) (`repo:artemnovitckii/claude-animation-skills`): method:render-a-style-locked-reel-shot-from-a-small-json-spec provenance names 'artemnovitckii claude animation skills'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:render-a-style-locked-reel-shot-from-a-small-json-spec method names 'mp4'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in artemnovitckii/claude-animation-skills at 53f914f7c694: README.md names 'ffmpeg'
- uses [three](../tool/three.md) (`tool:three`): read in artemnovitckii/claude-animation-skills at 53f914f7c694: README.md names 'three'
